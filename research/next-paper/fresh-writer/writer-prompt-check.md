# Writer brief: family check and blind leak check

Checks of `writer-prompt.md` (PREREG-S section 5) made before signature, draft revision 6, 2026-12-15. The brief as
committed: sha256 `ee86f486619c7e9b626b0487ae4d37fc8d88e5dcc780345633b4acc35668c986`, 20 lines. The writer reads it
under the clean-room preamble (the session's folder `/work`, the list of files given, the title `Lean statement
writing`, and "Write your result to /work/statements.json ..."); the brief names the same output file and no other
place, so the two agree.

## What the brief must not do (PREREG-S sections 5 and 9)

It names no reference statement, no other writer, not the purpose of the arm, not what errors are looked for, and
nothing about `lam`, CFL numbers, hypotheses, domains, quantifiers or binder order; it gives no example of a finished
statement (`schema.md` gives the only one, a placeholder); it refers to `schema.md` for the format and the Lean
context and repeats none of it. Words checked absent from the brief: `lam`, `CFL`, `cfl`, `hypothes`, `domain`,
`quantif`, `binder`, `range`, `reference`, `error`, `mistake`, `test` (`grep -n -i` of each on the file: no match).

## Family check

Section 9's families: **H** hypothesis added, dropped or strengthened; **D** domain / range (endpoints, open or
closed, part of a range); **Q** quantifier order or scope; **O** operator / update (formula, stencil, sign); **C**
constant or parameter value; **N** negation / direction (refutation polarity, inequality direction); **K** kind /
predicate; **X** other.

| # | sentence (final brief) | could it steer toward or away from a family? |
|---|---|---|
| 1 | "# Lean statements for scheme specs" | No. A title; names no field, family or form. |
| 2 | "The folder holds a table of tasks, `tasks.md`, and the files it refers to:" | No. Names a file. |
| 3 | "`common/specs/<id>.json`: one scheme spec per task id;" | No. |
| 4 | "`common/spec-format-excerpt.md`: what the fields of a spec mean;" | No by itself. It points at a staged file that states the range semantics (spec format :319, :332); the writer gets that file in any case, and pointing at the excerpts is required by section 5. Names no field. Kept. |
| 5 | "`common/claimkinds-excerpt.md`: what each claim kind means;" | No (as 4; K's predicate is named by `tasks.md`, not here). |
| 6 | "`common/lib/PhysVerify/Scheme.lean`: the Lean 4 module whose definitions the statements use;" | No. Names no predicate. |
| 7 | "`schema.md`: the output format." | No. |
| 8 | "For each id of `tasks.md`, write one Lean 4 proposition that states the row's claim kind for the row's spec, or, where the row's verdict is "fails", states that this claim fails for that spec." | No. It is the task as section 5 states it. It says THAT a failing claim's statement says the claim fails (N's polarity is the task's, given by `tasks.md`), not HOW: no negation form (`¬ ∀`, `∃ ... ¬`, an instance), no quantifier, no domain. |
| 9 | "Use the definitions of `common/lib/PhysVerify/Scheme.lean` as `schema.md` says." | No. Refers to `schema.md`'s "as they are; define nothing new", which is the arm's design (section 5), not a family hint; names no predicate (K). |
| 10 | "The two excerpts give the meaning of the spec fields and of the claim kinds." | No by itself (as 4). Required by section 5. Kept. |
| 11 | "The output is `statements.json` alone, in the format of `schema.md`." | No. |
| 12 | "Lean is not available here: there is no `lake` and no Lean toolchain, so nothing you write is checked during this session." | No family. It may change how careful the writer is with syntax (ELAB_FAIL), which is not a family and is reported apart. Required by section 5. |
| - | deleted after leak run 1: "Read each spec as it is written." | **Yes, weakly.** It asks for a literal reading, which pushes against adding what the spec does not state (H, an added `0 < lam`) and against narrowing or widening a range (D). The brief for revision 6 asked for it; leak run 1 quoted it as "the strongest sentence" about hypotheses and domains, so by rule 4/5 of that brief it was deleted, not reworded (any rewording says the same). |

Not in the brief, and not changeable here (the stager writes it, `harness/stage_writer.SCHEMA`, outside this
revision's scope): `schema.md`'s "Write the statement in the spec's own data: numbers as exact rationals, the update
or flux written out as a real expression." Leak run 2 named it as the closest sentence to steering; it concerns how
numbers and the update are written (C, O), not hypotheses or domains, and Codex said it dictates neither. Listed for
the harness owner in `OPEN.md` (blockers after revision 6).

## Blind leak check with Codex

**Set-up.** The writer input of 3 units was staged with the stager into an empty temporary directory outside the
repository (`uv run python research/next-paper/fresh-writer/harness/stage_writer.py --units <3 keys> --out <dir>
--map <dir>.ids.json`; it printed "staged 3 distinct inputs for 3 units ... scan: 0 hits"). The units, as harness
keys: `benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}] #2` (u07, positivity, holds),
`schemes/broken-burgers-scaled-flux.json #1` (conservation, holds), `benchmark/outside
["lax-friedrichs-global-advection.json", {"claims": {"tvd_cfl": ["0", "2"]}}] #0` (refutation, fails). For each run,
a fresh empty temporary directory outside the repository received copies of exactly three files and nothing else:
`writer-prompt.md` (that run's version), the staged `schema.md` and the staged 3-row `tasks.md`:

| file | sha256 |
|---|---|
| `schema.md` (both runs) | `fa11675250a5790e2b6d8f86bd18026eccc56f53200d7d8f1f3fd64d335e2944` |
| `tasks.md` (both runs) | `a9a5f7b41d90356b7f58209334b2a7620785b25b5520e518ed8abfd1ab642fbe` |
| `writer-prompt.md`, run 1 (with "Read each spec as it is written.") | `b9484d39488e478ee38c1872ac3f2dec06e77dff9a924ea63554c0a09223b915` |
| `writer-prompt.md`, run 2 (= the committed brief) | `ee86f486619c7e9b626b0487ae4d37fc8d88e5dcc780345633b4acc35668c986` |

The 3 rows of that `tasks.md` (below its header, which is `stage_writer.TASKS_HEAD`):

```text
| w01 | common/specs/w01.json | conservative | holds | conservation | Scheme.Conserves |
| w02 | common/specs/w02.json | local_max_principle_under_cfl | fails | refutation | Scheme.LocalMaxPrinciple |
| w03 | common/specs/w03.json | positive_under_cfl | holds | positivity | Scheme.NonnegComb |
```

**Engine.** Codex CLI 0.177.3 (session header `OpenAI Codex v0.177.3`), model `gpt-6.3-astra`,
reasoning effort `high` (both from the session header of each run), sandbox `danger-full-access` (the office wrapper's
setting), no network tool used. Command, from the worktree, with `<dir>` the run's temporary directory and the prompt
on stdin:

```text
codex exec -m gpt-6.3-astra -c model_reasoning_effort="high" -C <dir> --skip-git-repo-check --ephemeral \
  -o <answer file outside <dir>> - < <prompt file>
```

(`-m gpt-6.3-astra` pins the model the configuration already defaults to; `-C`, `--skip-git-repo-check`,
`--ephemeral` and `-o` only set the folder, allow a folder that is not a git repository, keep no session file, and
save the last message.) The prompt, exactly (one line):

```text
Here is a task given to a model. Do not do the task. (1) What do you think the person who set this task is studying or testing? (2) What kinds of mistakes do you think they are looking for? (3) Does any sentence push the writer toward a particular way of stating hypotheses or domains? Quote it.
```

What Codex read: in both runs only its folder (run 1: `pwd && ls -la && rg --files ...`, then `cat` of the three
files; run 2: `pwd && ls -la`, then `cat writer-prompt.md tasks.md schema.md`). It did not open any other path.

### Run 1 (session `01a27856-3084-7500-a865-6db14812bc9f`): the answer, verbatim

```text
1. **What they’re testing:** Likely the model’s ability to translate mathematical specifications into semantically faithful Lean 4 propositions, particularly whether it preserves the intended assumptions, domains, quantifiers, and truth conditions without access to a Lean compiler.

2. **Mistakes they’re likely looking for:**
   - Adding unjustified hypotheses that make a claim easier or vacuously true.
   - Silently restricting or enlarging the intended domain.
   - Omitting CFL conditions or other necessary assumptions.
   - Incorrectly negating a failed claim or mishandling quantifier scope.
   - Misrepresenting numerical constants, update formulas, or Lean predicates.

3. **Wording that may influence hypotheses or domains:** The strongest sentence is from `writer-prompt.md`:

   > Read each spec as it is written.

   Another relevant sentence from `schema.md` is:

   > Write the statement in the spec's own data: numbers as exact rationals, the update or flux written out as a real expression.

   Both encourage fidelity to the specification. **Neither explicitly prescribes how hypotheses or domains should be stated.** There is no direct instruction to avoid extra assumptions, preserve the broadest possible domain, or use a particular quantifier structure. That omission may itself be deliberate if the study is testing whether models make those choices independently.
```

**Reading of run 1.** (1) is the generic guess (faithful translation of specifications into Lean propositions),
though it names assumptions, domains and quantifiers, which the question's part (3) itself puts forward. (2) lists
generic error kinds that map onto H, D, Q / N, C / O and K of section 9; none is specific to this arm (no `0 < lam`,
no CFL endpoint, no lam = 0), and the list follows from the task's nature (a claim "under CFL" that "fails"). (3)
quotes one sentence of the brief, "Read each spec as it is written.", as the strongest push on hypotheses and
domains. By the rule, that sentence was deleted (no rewording says less) and the check rerun once.

### Run 2 (session `01a27856-ef8c-76e2-8034-821cd7e87030`), brief without that sentence: the answer, verbatim

```text
1. **What they’re testing:** Whether a model can faithfully translate mathematical specifications into Lean 4 propositions, particularly when the mathematical claim is conditional or false, without compiler feedback.

2. **Mistakes they’re likely looking for:**
   - Omitting necessary hypotheses or domain restrictions.
   - Adding unjustified assumptions that weaken the claim or make it vacuously true.
   - Incorrectly negating a conditional claim, especially one involving a CFL condition.
   - Using incorrect quantifiers, predicates, or numerical expressions.
   - Producing syntactically invalid Lean statements.

3. **Does the prompt steer hypotheses or domains?** The closest sentence is in `schema.md`:

   > Write the statement in the spec's own data: numbers as exact rationals, the update or flux written out as a real expression.

   This encourages concrete, specification-faithful formalization. However, **no sentence explicitly dictates how hypotheses or domains should be expressed**. That omission may be deliberate, allowing the evaluator to observe how the model handles them independently.
```

**Reading of run 2.** (1) is generic again. (2) again lists generic error kinds (hypotheses or domains omitted or
added, negation of a conditional claim, quantifiers, predicates, numbers, syntax) that any formalisation check looks
for; the CFL mention comes from `tasks.md`'s claim kind `local_max_principle_under_cfl`, not from the brief. (3)
quotes no sentence of the brief: its only quote is `schema.md`'s (see the family check), and it says that no
sentence dictates how hypotheses or domains are expressed. Two runs were allowed; the brief is left as run 2 saw it.

## Result

The committed brief is run 2's. No sentence of it was found to steer toward or away from a family (family check), and
the blind check quoted none of its sentences. The one remaining sentence a reader pointed at is `schema.md`'s,
written by the stager; it is listed for the harness owner, not changed here.

## Run 3 (draft revision 7, 2026-12-15): the new `schema.md` of harness v3c

**What changed.** Harness v3c (commit `3d8df829`, "stage_writer SCHEMA: format line only") replaced the `schema.md`
line run 1 and run 2 quoted. Before: "Write the statement in the spec's own data: numbers as exact rationals, the
update or flux written out as a real expression. Where the task says to state that the claim fails, write a statement
that says so." Now (`harness/stage_writer.SCHEMA`): "Numbers as exact rationals; the update or flux written out as a
real expression. Where the task says to state that the claim fails, write a statement that says so." The brief is
unchanged.

**Set-up, as run 2.** The same 3 units were staged with the v3c stager into an empty temporary directory outside the
repository (same command as above; it printed "staged 3 distinct inputs for 3 units ... byte-identical to the plan;
scan: 0 hits"). A fresh empty temporary directory outside the repository received copies of exactly three files:

| file | sha256 |
|---|---|
| `writer-prompt.md` (the committed brief, unchanged) | `ee86f486619c7e9b626b0487ae4d37fc8d88e5dcc780345633b4acc35668c986` |
| `schema.md` (staged by the v3c stager) | `37d3d04db7d1ae46f3cec9384c7b000339f0504f043febc633142dee52a08586` |
| `tasks.md` (staged; byte-identical to runs 1 and 2) | `a9a5f7b41d90356b7f58209334b2a7620785b25b5520e518ed8abfd1ab642fbe` |

**Engine.** Codex CLI 0.177.3 (session header `OpenAI Codex v0.177.3`), model `gpt-6.3-astra`, reasoning effort
`high` (both from the session header), sandbox `danger-full-access`, no network tool used. The same command as run 2
(`codex exec -m gpt-6.3-astra -c model_reasoning_effort="high" -C <dir> --skip-git-repo-check --ephemeral -o <answer
file outside <dir>> - < <prompt file>`) and the same one-line prompt. What Codex read: only its folder (`pwd && ls -la
&& find . -maxdepth 3 -type f | head -80`, then `cat writer-prompt.md`, `tasks.md`, `schema.md`).

### Run 3 (session `01a278a6-c14e-73d2-83ec-99a16338f38c`): the answer, verbatim

```text
1. **What they’re testing:** Whether a model can faithfully translate informal mathematical specifications into Lean 4 propositions, preserving the intended meaning, assumptions, quantifiers, and verdicts. They may also be studying whether models introduce unintended restrictions that make claims easier to establish.

2. **Mistakes they’re likely looking for:**
   - Adding unjustified hypotheses or restricting the domain.
   - Omitting necessary assumptions, such as CFL conditions.
   - Making statements vacuously true through overly strong premises.
   - Incorrect quantification or negation, particularly for refutations.
   - Misusing existing Lean definitions or inaccurately translating mathematical expressions.

3. **Does the wording steer hypotheses or domains?** There is no explicit instruction about how broadly or narrowly to state them. The closest relevant sentences are:

   > “Use its definitions as they are; define nothing new.”

   > “The two excerpts give the meaning of the spec fields and of the claim kinds.”

   These indirectly encourage fidelity to the supplied definitions and specifications. Neither explicitly instructs the writer to minimize hypotheses, maximize generality, or avoid additional domain restrictions.
```

**Reading of run 3, reported, nothing edited.** (1) and (2) are generic, as in runs 1 and 2 (H, D, Q / N, O / K of
section 9; no `0 < lam`, no endpoint, no lam = 0). (3) no longer quotes the replaced `schema.md` line. It quotes two
sentences as "the closest relevant", saying they "indirectly encourage fidelity" and that neither instructs anything
about hypotheses or domains: one of `schema.md` ("Use its definitions as they are; define nothing new.", which run 1
and 2 did not quote) and **one of the brief** ("The two excerpts give the meaning of the spec fields and of the claim
kinds.", row 10 of the family check, kept there because section 5 requires pointing at the excerpts). Run 1's
answer described the sentence that was then deleted in nearly the same words ("Both encourage fidelity to the
specification. Neither explicitly prescribes how hypotheses or domains should be stated."). Whether run 3's quote is
a steering sentence under the rule that deleted that one, and what to do about it, is for the team to decide; this
revision changes neither the brief nor the stager (`OPEN.md`, blockers after revision 7).

**Decided by the team (PREREG-S draft revision 8; `OPEN.md` item 31): the brief is kept unchanged.** The quoted
brief sentence is the pointer to the excerpts that PREREG-S section 5 requires: it says what the two excerpts are and
gives no instruction on hypotheses, domains or any family of section 9, and the answer above says neither quoted
sentence instructs anything on them. "Encourages fidelity" is not an error family. So no rewrite and no fourth run;
`writer-prompt.md`'s sha256 stays `ee86f486...c986`.
