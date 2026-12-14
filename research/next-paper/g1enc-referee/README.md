# G1-enc referee bundles (staged, not run)

Use **v2** (below). v1 (further down) showed the referee that every statement had been accepted by Lean and gave it
the spec authors' answers; it is kept because v2 is built from it, and must not be given to a referee.

Nothing here has been run by a referee yet.

## v2: blind bundles with seeded errors

The measurement plan is `PREREG.md` (final: agreed by the team on 2026-12-14 before any referee run; later changes
only as dated amendments). In short: five bundles of the same 24
units. b0 holds the 24 originals; b1..b4 each hold 7 mutants among the 24 (28 in all, 12 hyp-strengthening, 16
claim-changing), and the referee is told only that "some bundles may contain errors, possibly none". `score.py` gives
the catch rate on mutants and the false-alarm rate on originals.

The bundles, the answer key and the mutant generator are **held** until the referee runs are done: this repository
is public, and each of them shows which units are mutated (b1..b4 by a diff against b0 or the v1 statements; the
generator by being run). `PREREG.md` section 9 gives the sha256 of each, and they are published here unchanged after
the runs. The held files exist at commit `e2c7d117` on an unmerged branch AND as a tar archive
`g1enc-held-e2c7d117.tar` (a `git archive` of `research/next-paper/g1enc-referee` and
`tests/test_g1enc_referee_v2.py` at `e2c7d117`; tar sha256
`6ee471e04d635ef4b2f583bec60f5d5dc772d06b0d04acfd97d79ded5a0b45b8`) kept in two private places on the team's
machine, one of them `~/office-persist/`. Every member was checked against section 9 on 2026-12-14 (all six match).

### Files on main

- `PREREG.md`: the measurement plan, with the sha256 of every held file (section 9).
- `score.py`: the scoring rule (reads `mutants/key.json` and one `review.json` per bundle).
- `prompt-v2.md`: the referee brief, byte-identical to the held `v2/prompt.md` (the same for every bundle and both
  referees).
- `build_v2.py`: writes the brief, `v2/common/` and b0 from public inputs; it picks no mutant (see below).
- `stage_run.py`: stages one referee session from the held files under the neutral name `bundles/x/`, after checking
  them against PREREG.md section 9 and scanning for bundle ids (see "To run it").
- `tests/test_g1enc_prereg.py` (repository root): PREREG lists a sha256 for each held path; a held path that is
  present must match it; `score.py` scores a made-up key and reviews; the bar's integer thresholds, the pinned
  models and the status line are in PREREG.md; `--located` counts on two made-up reader files.

### Held files (listed by path, not present on main)

- `v2/prompt.md`: the brief (= `prompt-v2.md`).
- `v2/common/`: what every bundle shares, byte for byte: `specs/` (redacted), `lib/PhysVerify/` (proofs and
  comments removed), `claimkinds-excerpt.md`, `spec-format-excerpt.md`.
- `v2/bundles/b0..b4/statements/<tag>.lean`: the 24 statement files of the bundle (same file names in every
  bundle); `v2/bundles/<b>/files.txt`: the bundle's `--file` list (repo-relative; common/ plus its statements;
  the brief is passed separately).
- `v2/MANIFEST.json`: per spec the source and redacted sha256, proofs removed per library file, bundle sizes, the
  scan's token list and allowed identifiers, and the sha256 of every file `build_v2.py` writes.
- `mutants/key.json` (the answer key: per bundle and unit, mutated or not, operator, class, diff, and for each
  mutant the Lean text before and after), `mutants/rejects.json` (every rejected candidate and why),
  `mutants/elab.json` (Lean results). Not referee-visible and in no `files.txt`.
- `mutate.py`: builds the candidate pool, runs Lean on it, selects the 28 mutants and writes b1..b4 and `mutants/`.
  Held because its seed is a constant in the file and its selection runs on public inputs, so running it would
  rebuild the key.
- `tests/test_g1enc_referee_v2.py` (repository root): needs the held files; it comes with them.

### How it is made (with the held files present)

    uv run python research/next-paper/g1enc-referee/build_v2.py            # v2/prompt.md, v2/common/, b0, files.txt
    uv run --with sympy==1.13.3 python research/next-paper/g1enc-referee/mutate.py   # pool, Lean, b1..b4, mutants/
    uv run python research/next-paper/g1enc-referee/build_v2.py            # again: files.txt and MANIFEST of b1..b4
    uv run python research/next-paper/g1enc-referee/build_v2.py --check    # writes nothing; exit 1 on any problem
    uv run --with sympy==1.13.3 python research/next-paper/g1enc-referee/mutate.py --check   # same, no Lean

On main alone, the first `build_v2.py` line still works (it writes the brief, `v2/common/`, b0 and its `files.txt`
from public inputs); `--check` compares against the held `v2/`, so it fails until they are published.

`mutate.py` needs sympy (not a dependency of the package, hence `--with`) and, without `--check`, the built Lean
library (`lake exe cache get && lake build PhysVerify.UpdateOrder PhysVerify.Discrete PhysVerify.Kernel
PhysVerify.Update` in `lean/`: 240 s + 98 s on the 4-CPU worker VM). Times measured there: pool of 538 candidates
with the equality checks, 606 s; Lean, one file with all 545 statements (24 originals + 521 candidates that passed the
equality checks), 120 s; each stripped library file, 7-10 s.

**What v2 changes against v1** (the three ways v1 showed the answer, plus two found while building it):

1. Statement files: no "accepted by Lean as theorem `cert_i` (status ...; axioms ...)" line; part 1 is "the
   certificate statement", part 3 "the claim, as the meaning theorem states it"; no repository path of the spec.
   Parts 2-4 as in v1. `build_v2.load_units` checks that each v1 part 1 equals the writer's statement on this commit.
2. `lib/`: every `theorem` / `lemma` body is replaced by `:= by sorry` (`strip_proofs`: 49 in the five complete files;
   the two excerpts hold definitions only) and every comment and docstring is removed (`strip_comments`): the
   library's docstrings say "What a `VERIFIED` ... certificate proves". Definitions are kept whole. Each of the five
   complete stripped files elaborates against the real library (`mutants/elab.json`, `lib_files`: return code 0, one
   `sorry` warning per removed proof).
3. `specs/`: `redact_spec` parses each spec, drops the keys `true`, `expect` and `why` from every JSON object, keeps
   every other key in its order, and prints `json.dumps(obj, indent=2, ensure_ascii=False) + "\n"`. Sources and
   results:

| spec copy | source sha256 | redacted sha256 | keys removed |
|---|---|---|---|
| `specs/kernels/central-quartic-adjoint-symplectic-euler.json` | `d868dffb40a4c34d…` | `a5fd3809d4257248…` | 9 |
| `specs/kernels/central-quartic-explicit-euler.json` | `61391ea28e1f0851…` | `3e1c9aa6bb428c95…` | 9 |
| `specs/kernels/central-quartic-symplectic-euler.json` | `2f2bf7a85d4f888e…` | `ddc82f2f533a9505…` | 6 |
| `specs/kernels/central-quartic-verlet.json` | `780ac909366185a6…` | `9a539c66e3350d2b…` | 6 |
| `specs/kernels/oscillator-adjoint-symplectic-euler.json` | `38e7e6cc5d4dee9a…` | `82daec14d57d8607…` | 6 |
| `specs/kernels/oscillator-implicit-midpoint.json` | `e8bac58c73cf627f…` | `7193c66b64a9c7f1…` | 9 |
| `specs/kernels/oscillator-symplectic-euler.json` | `69b72a414a17bfc9…` | `4a3726a514243e22…` | 12 |
| `specs/variational/central-quartic-explicit-euler.json` | `04b26076c5053b18…` | `0cbce88c4cc1111d…` | 9 |
| `specs/variational/central-quartic-symplectic-euler.json` | `1b93dd1bd179ee79…` | `9f447906e7bf81d8…` | 6 |
| `specs/variational/central-quartic-trapezoid.json` | `0c080ca673271906…` | `1b26dbe91dab8d37…` | 12 |
| `specs/variational/central-quartic-verlet.json` | `a7ed616eac872c93…` | `a83faab021e23700…` | 6 |
| `specs/variational/free-particle-2d.json` | `a3b570e38c3c541d…` | `9efea5926186806f…` | 9 |
| `specs/variational/kepler-trapezoid.json` | `6ab5e10875732f6f…` | `02eb7e00cb94b8ec…` | 6 |
| `specs/variational/oscillator-implicit-midpoint-map.json` | `0fb28e01ab9fced2…` | `1545a15f29c568d3…` | 9 |
| `specs/variational/oscillator-midpoint.json` | `ef5ac0d92677ed61…` | `839717dfd0e81087…` | 9 |
| `specs/variational/oscillator-rectangle-rule.json` | `6f1e12b309d9156a…` | `4f736025f4204432…` | 15 |
| `specs/variational/oscillator-symplectic-euler-map.json` | `8f9a1609e7583479…` | `52085e82e1260fbd…` | 12 |

   (full hashes in `v2/MANIFEST.json`; the source hashes equal v1's `SHA256SUMS`.)
4. The brief: v1's "Lean accepted a proof of it ... Assume each statement ... is a theorem" and "Lean proved the
   identity drift = h^(p+1)·R" are gone, as is the paragraph about the spec fields. It says that every proof was
   removed on purpose and nothing says whether a statement has a proof, adds exactly "Some bundles may contain
   errors, possibly none. Judge each unit on its own.", and gives no rate or count.
5. `claimkinds-excerpt.md` keeps only section 1 (the registry entries); v1's section 2, the printed meaning texts,
   is keyed by `VERIFIED` / `REFUTED`. In `spec-format-excerpt.md`, the quoted format descriptions mentioned the
   removed fields; `QUOTE_EDITS` in `build_v2.py` lists the four cuts (each applied an exact, asserted number of
   times) and one shortened parser error message, and the excerpt's intro says so.

### The forbidden-token scan (`build_v2.py --check`)

Scanned: `v2/prompt.md` and every file in every bundle's `files.txt` (147 files: the brief, 26 common files, 5 × 24
statement files). Tokens, case-sensitive substrings: `accepted`, `verified`, `proved`, `cert_`, `axiom`,
`sorry-free`, `expect`, `"true":`, `why`, `VERIFIED`, `REFUTED`, `TRAP`, and (added) `Accepted`, `Proved`,
`refuted`, `Refuted`, `status`. A hit is allowed only inside the uniform note on removed proofs (which in fact holds
none of the tokens) or inside an identifier that the real Lean library declares; result: 0 forbidden hits. The
allowed identifier hits are the library's own names, the same in every bundle: `del_verified_meaning` (12: the
part-3 comment of the two `del_equations` units in each bundle, and the library), `*_verified_nonempty`,
`*_refuted_meaning`, `DELRefuted`, `DMomentumRefuted`, `UpdateRefuted`, `KernelRefuted`, `OrderRefuted`,
`UpdateOrderRefuted`, `KernelOrderRefuted`, `order_refuted_lower`. Not scanned for (they cannot be removed without
renaming the library): the certificate predicates `DELVerified`, `UpdateVerified`, ... in every statement; they are
the same in originals and mutants.

`--check` also fails if a bundle does not hold exactly the 24 units, if a statement file differs from b0's where the
key says original (or equals it where the key says mutated), if a `files.txt` is not what it should be or names
anything under `mutants/`, or if a bundle is over 300 KB. Every bundle (files.txt contents plus the brief) is about
196 KB; the exact sizes are in the held `v2/MANIFEST.json`.

### The mutants

This section describes the held generator in general terms; the per-mutant list (bundle, unit, operator, diff) is
in the held `mutants/key.json` and is not on main.

`mutate.py` (held; its docstring) gives the operators, the classes, and how equality and difference are decided;
summary:
each operator changes one piece (D, J, Ld, cs, Phi, P or p) as a parsed Lean term; the statement is re-composed from
the pieces with the writer's templates and parts 2-4 are re-rendered by the same `render` as the originals, so the
copies of a piece inside part 1 and parts 2-4 always agree. The parser/printer round-trips every original piece, and
`compose` reproduces every original statement byte for byte (both asserted on each run). For order claims whose
map, J or p changed, R is recomputed with the writer's polynomial printer (which reproduces every original R); where
no polynomial h^(p+1) remainder exists, R is kept and the key says the statement is false.

Pool: 538 candidates (all sites, at most 2 per unit, operator and variant, seeded). Rejected: 17 `equal` (for
example J -> 2J, or swaps that only reorder a product; listed in `mutants/rejects.json`), 0 `undecided`, 0
`does-not-elaborate`. All 521 others, and the 24 originals, elaborate as `def ... : Prop := <statement>` in a file
importing `PhysVerify.UpdateOrder` and `PhysVerify.Discrete` (Lean 4.30.0-rc1). The design (seeded, `select`): per
bundle 3 hyp + 4 claim, each unit at most twice over b1..b4, no unit twice in a bundle, least-used units and
least-used diff shapes first.

Per operator (totals only, as in PREREG.md section 2): a 2, b 2, c 2, d 2, e 2, f 2, g 3, h 7 (6 narrow, 1 wide),
i 6.

### To run it (not done here)

Every session is staged by `stage_run.py` (this folder; v1's `stage.py` is a different script) from the held files,
outside the repository, under a neutral name: `<out>/common/` and `<out>/bundles/x/statements/`, with the same id `x`
for every bundle. The clean room copies an absolute `--file` to `/work/<basename>`, so every session sees
`/work/common/...` and `/work/bundles/x/statements/<tag>.lean`: the five sessions differ only in the content of the
statement files. `<held>` is a directory holding `research/next-paper/g1enc-referee/v2` (the held commit, or the
held tar unpacked under /tmp). The run id must be neutral (not `b0`..`b4`); the team writes the run-id -> bundle
map to a private run log BEFORE each spawn, and publishes it with the held files after the runs.

    uv run python research/next-paper/g1enc-referee/stage_run.py --held <held> --check-all   # all five, in a temp dir
    uv run python research/next-paper/g1enc-referee/stage_run.py --held <held> --bundle bN --out /tmp/g1enc-stage/<run>

`stage_run.py` refuses (exit 1, and removes `<out>`) unless the `v2/` listing hash and `v2/MANIFEST.json` equal
PREREG.md section 9 (read from PREREG.md), the brief `prompt-v2.md` has its registered sha256 and equals the held
`v2/prompt.md`, every staged file is byte-identical to its held source, and no staged path, no staged byte and no
byte of the brief holds a bundle id `b0`..`b4` as a token or one of `build_v2.py`'s forbidden tokens (outside the
Lean library's own identifiers). `--check-all` also checks that the staged listing (sorted, and in directory-walk
order, which is the order the clean room lists files in) is the same for all five bundles. On success it prints the
two spawn commands for that directory, one per referee:

    office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high \
        --title 'G1-enc statement review' --output review.json --task-file <repo>/research/next-paper/g1enc-referee/prompt-v2.md \
        --file /tmp/g1enc-stage/<run>/common --file /tmp/g1enc-stage/<run>/bundles
    # second rater, same staging and brief, Claude engine (model claude-opus-5-5, effort high: the office's session
    # setting, which has no per-run flag; check it before each run, and the manifest must record these):
    office spawn --clean --title 'G1-enc statement review' --output review.json --task-file ... --file ... --file ...

There is no `--save-as`: each `review.json` comes back through the team, which files it by the run log as
`runs/codex/<bN>.json` or `runs/claude/<bN>.json`. Then:

    uv run python research/next-paper/g1enc-referee/score.py --reviews research/next-paper/g1enc-referee/runs/codex \
        --second research/next-paper/g1enc-referee/runs/claude [--located readerA.json readerB.json]

Models and efforts are pinned in PREREG.md section 3 (Codex `gpt-6.3-astra` / `high`, Claude `claude-opus-5-5` /
`high`). `score.py` prints the bar (PREREG.md section 5) per referee; `--located` reads the two readers' located
files for the catches of the `--reviews` referee (run it again with the other referee's reviews as `--reviews` for
its l). Nothing in v2 was written with Codex's help.

Caution: the clean room shares the network, and this repository is public. The key and the bundles are held, but
main holds the original statements (v1's `statements/`, whose part 1 equals b0's) and v1's answer fields. A referee
that fetched them could diff its bundle against the originals and would be unblinded; PREREG.md section 8 makes any
network call in the audit a failed run.

## v1 (superseded)

Inputs for a blind referee of the deep-embedding Lean statements behind 24 VERIFIED verdicts on main: every
VERIFIED verdict in MAIN_STORE (`papers/scheme-claims/lean_measured_key_60c39062c670.json`) whose claim kind is
`del_equations` (2), `discrete_momentum_conserved` (5), `update_conserves` (10) or `update_conserves_order_p` (7).
See `research/next-paper/inventory.md`, the note "G1 through a meaning theorem". The referee is to be a Codex
session in the clean room. It sees only the files in `files.txt`. Its brief is `prompt.md`, and its output is one
file, `review.json`.

### How it was made (v1)

`stage.py` (in this folder) writes everything except this README's prose and `prompt.md`:

    uv run python research/next-paper/g1enc-referee/stage.py           # (re)write the bundle
    uv run python research/next-paper/g1enc-referee/stage.py --check   # exit 1 if anything here differs

It reads the repository and writes only in this folder. It runs no Lean. Each statement is obtained by two routes,
and the script stops unless they agree:

1. **Replay against the store.** For each spec, the checker's own Lean path (the `judged` unit of
   `papers/scheme-claims/measure_lean.py`, which calls `physverify.variational.judge_file`) runs under
   `measure_lean.Replay` on MAIN_STORE, which answers every Lean call from the store by the sha of the theorem file.
   The script captures each file's text and checks three things: no theorem is missing from the store; the
   (name, sha) list equals the one the store records for that spec, in order; and the replayed verdicts equal the
   store's. So part 1 of each statement file is the text Lean accepted.
2. **The writer.** `physverify.variational.statement("verified", I, c)` on the freshly loaded spec must equal the
   statement cut out of the replayed file. Each named piece in part 2 (`update_terms`, `lean_terms`, `lean_laws`,
   `Kernel.lean_prog`, `order_remainder_lean`) must occur verbatim in it.

For every unit, the Lean key recorded with the spec in MAIN_STORE equals `measure_lean.lean_key()` at this commit
(`units.json`, `unit_key_matches_head`).

Part 3 of each statement file (the claim) is written by `claim_text` in the script from the meaning theorem's
statement. It is our transcription, not something Lean checked, and the referee is asked to check it. Part 4 is
printed by the script's own reader of the Lean `Expr` syntax (`Dec`, written from the Lean constructors, not from
the Python writer's data). It too is an aid that the referee is told not to trust.

### Files (v1)

- `statements/<tag>.lean` (24): tag = `{ker|var}-<spec stem>-c<claim index>-{del|dmom|upd|ord}`.
- `specs/{variational,kernels}/*.json` (12): byte-identical copies of `benchmark/{variational,kernels}/*.json`.
- `lib/PhysVerify/`: verbatim copies of `Expr.lean`, `Discrete.lean`, `Update.lean`, `Kernel.lean` and
  `UpdateOrder.lean`. Excerpts: `Deriv.lean` lines 1-99 (vars, dir, diffOK, physOK, deriv) and `EulerLagrange.lean`
  lines 1-62 and 144-177 (NoAccel, Claims, PhysOK; the continuous-layer certificates sit next to them and are left
  in). Trimmed: the rest of Deriv.lean and EulerLagrange.lean (proofs of the chain rule, continuity and the
  continuous-layer meaning theorems, about 530 lines), and every other library file.
- `claimkinds-excerpt.md`: `physverify/claimkinds.py:9-16` and `:371-395` (the four kinds), plus the printed
  meaning texts `physverify/variational.py:272-308` and `physverify/kernel.py:100-119`.
- `spec-format-excerpt.md`: how a spec file is read (`physverify/variational.py:8-35, 116-127, 563-578, 653-658`,
  `physverify/kernel.py:4-19, 54-61`, the expression parser `physverify/expr.py:37-163`). The brief asks for this
  list, but without these conventions the referee would have to guess what `x_2`, the implicit `h > 0` or a
  multi-step `update` mean.
- `files.txt`: the `--file` list (repo-relative, so the clean room takes them from main; this folder is
  gitignored and committed with `git add -f`). `prompt.md` is not in it. It is the brief.
- `units.json`: the unit list with the store's theorem sha per unit (not given to the referee).
- `SHA256SUMS`, `stage.py`, this README: not given to the referee.

### To run it (v1: do not)

After merge, something like:

    office spawn --clean --codex --title "G1-enc referee" --output review.json \
        --task-file research/next-paper/g1enc-referee/prompt.md \
        $(sed 's/^/--file /' research/next-paper/g1enc-referee/files.txt)

The clean room places repo-relative files at `/work/<path>`, which is what `prompt.md` assumes. `--save-as` would
commit `review.json` to the worker's branch.

### Checksums (v1)

<!-- sha256 begin -->
Referee bundle (files.txt): 50 files, 236301 bytes. SHA-256 of every file in this folder but README.md and SHA256SUMS (the same list is in SHA256SUMS):

```
9738b6ab2f70d567de19a7ff485eb8fe8616fb0cd6fcfd900e4e6adfbd62baba  claimkinds-excerpt.md
ea164df27991867f0978a3a1c8a83c186827ee5c3735b4178b8cbb6d0dfff644  files.txt
55e0f80574826a50a9919a1d2ae33d9599df28cff94f94626d0c5de3f5343ded  lib/PhysVerify/Deriv.excerpt.lean
b1a63782b191a86baf6f712128bcf5d0cacf2873c6d546ce235e2abe840b78d4  lib/PhysVerify/Discrete.lean
d85a92d2f11cdc7230f6545a2cb7ac1078a611ea762e45b5784211f29f0337b9  lib/PhysVerify/EulerLagrange.excerpt.lean
314070a64bff84ad36ea93955221121b42d8b55128f690beace3a5f28ee21614  lib/PhysVerify/Expr.lean
364ba379141fec8abb585a2a4d6aa691f91e6209ac0e218606fd83a49aef4f93  lib/PhysVerify/Kernel.lean
d51eadf2367bec251308e93c5d4b1e85095d359e343e555c079acff4c15bcdf4  lib/PhysVerify/Update.lean
b5b2102b023c2ade7efbe73968319cfc2648bb28934236d8d24163d8c26812ec  lib/PhysVerify/UpdateOrder.lean
6b694ce7aaaccc16220f3a9936376b74f2fbe57994873ad18b73ee50208d54cd  prompt.md
c1a39e8cace8a635b8bb0dd17cd93a509d44310031b4f2af415000acb0a6b30d  spec-format-excerpt.md
d868dffb40a4c34d314f45aa5bf99c2b8344569676d57efa25622245fe0adda9  specs/kernels/central-quartic-adjoint-symplectic-euler.json
61391ea28e1f0851d60d189b829ad13cd0ab23f6a706b573436097cb6c5f52a3  specs/kernels/central-quartic-explicit-euler.json
2f2bf7a85d4f888ed8ffdfeed90a5f085f067b30cd2b1c53c0a4bd104a9cb843  specs/kernels/central-quartic-symplectic-euler.json
780ac909366185a661c120f37579922bcf9712994c3eaa6b671bbab6fd4d07a8  specs/kernels/central-quartic-verlet.json
38e7e6cc5d4dee9a35228e5b9c863b40044aa3875cc5aecd9a727d90a0d76a08  specs/kernels/oscillator-adjoint-symplectic-euler.json
e8bac58c73cf627fd035b039c012472e929bf5540c408b62895bf76052b8ea2b  specs/kernels/oscillator-implicit-midpoint.json
69b72a414a17bfc99aeaa7ad3d58d5f6c141df83f404ba28c98269ea5b740592  specs/kernels/oscillator-symplectic-euler.json
04b26076c5053b18f051c1b605763fe53b5c3e313ab3977c5174eff1bd5fd02e  specs/variational/central-quartic-explicit-euler.json
1b93dd1bd179ee79afc28e256bae6bd1a76b8108f5e93006755221693ce72f78  specs/variational/central-quartic-symplectic-euler.json
0c080ca67327190645daac7f13309ed4c2bae27087ac5ccb709a66621666d4bf  specs/variational/central-quartic-trapezoid.json
a7ed616eac872c9398ffb4b4ed493f7427d1612c7b76d7d268dab41fb7fe8894  specs/variational/central-quartic-verlet.json
a3b570e38c3c541d9087360a14c9db021ebecfde6bccffacedeef3212f0d1576  specs/variational/free-particle-2d.json
6ab5e10875732f6f188682af09e5ce3b48ccc81a3061b8a62600cbce542baa96  specs/variational/kepler-trapezoid.json
0fb28e01ab9fced278153e4f75c994797f182c5a2e603d6f58bf36ebc85fff86  specs/variational/oscillator-implicit-midpoint-map.json
ef5ac0d92677ed6162583026cafe32280e20a92d0227d2e685b8955751253392  specs/variational/oscillator-midpoint.json
6f1e12b309d9156a6321837bfcaf74d4f4ce3cf9baaded3f84f9d24f755e934a  specs/variational/oscillator-rectangle-rule.json
8f9a1609e7583479581b0c930cce62189a84bd43731b182773c6f27ab8df0139  specs/variational/oscillator-symplectic-euler-map.json
6cd608e1ed375bbde9b342363136131164ed3dd02dd0f02782a5e3110b8453d4  stage.py
46a40c85802675ea02959f32b97b8a3703a7b4e028c3c8339828f37b81a2f09e  statements/ker-central-quartic-adjoint-symplectic-euler-c0-upd.lean
0e82a97721b5bd352732087d9853600a05d872e5911384a77f3a4899af62631a  statements/ker-central-quartic-adjoint-symplectic-euler-c2-ord.lean
780a9fcebb61913d84dfc6179f29719454aef9ea0fe45bc38faf6642cbaf28f5  statements/ker-central-quartic-explicit-euler-c1-ord.lean
beadf323dc932f9da02f41562d8df02b4f74dbf9584b777d5f6da67dbcbbe430  statements/ker-central-quartic-symplectic-euler-c0-upd.lean
baf47658bc4a26b49d02ffe56967ef28d82c11de2edfa0f541d6f722ba1fb5c8  statements/ker-central-quartic-verlet-c0-upd.lean
de8865b6046a2c7abcfe76caa69a21341f3b141f96f1003ba736ee6205bdfcef  statements/ker-central-quartic-verlet-c1-ord.lean
db9b51d05b074ad1135f4ee8ff9a512e4a86325c6ceca7b4268f5f0c21036a26  statements/ker-oscillator-adjoint-symplectic-euler-c1-upd.lean
fd0aa3459997470f22c371159d209a49020e775362927f72ecc89a26ae7f8e1c  statements/ker-oscillator-implicit-midpoint-c0-upd.lean
301c5b07d0a0694c92de1982d520b9b526d0c38a8f110623c32593be14dde49e  statements/ker-oscillator-symplectic-euler-c1-upd.lean
f8ff150d7a46e422ffe0ff7a8a14725e7c45b8e3b44c20442f91a50d59da12fb  statements/ker-oscillator-symplectic-euler-c2-ord.lean
c501f2434d53e0b723b53703fc83fe143e2fd5b38cf8f02b7611e49d36eef839  statements/var-central-quartic-explicit-euler-c1-ord.lean
ab2bc15e7773c3f7824448e6907a7171df6bbaaeae991eea9a9e753b8c295da1  statements/var-central-quartic-symplectic-euler-c0-upd.lean
7f9463730bca0b29f23c075df7e66b7086136cb0d3a4f30a2fc8907b08b3984c  statements/var-central-quartic-trapezoid-c0-dmom.lean
9f04fe2f0f9018e9fb3e5483e6e68245d476d02a138e8a7d37088307de81f32d  statements/var-central-quartic-verlet-c0-upd.lean
5fef26e4aa65cb21ab7971980388fd060ee3420194153855ed8bf65eef264cd4  statements/var-central-quartic-verlet-c1-ord.lean
bb2df8014654f37cd1db8ecc1ce669d7b1390bf488d15beaf63898230ed6cd31  statements/var-free-particle-2d-c0-dmom.lean
f29ccd3d64052b54f08786ff9fdf8359f939f47e9af4e7413769d63c454051a6  statements/var-free-particle-2d-c1-dmom.lean
eaa27d51a34d776dc846e81681f6894582db750c70861b6046f98ca5bef0b8b0  statements/var-kepler-trapezoid-c0-dmom.lean
8aaa3edf1dbd42239671fc33e95ed0f086ac7c97d4d893ab43b5a10488ed3347  statements/var-oscillator-implicit-midpoint-map-c0-upd.lean
30200a3008cfc2ec31327087e9458473e11a92416f644356d9a9104eb94844b1  statements/var-oscillator-midpoint-c0-del.lean
2a3520cd6be0d536763cd7b557cdd471832b2084ffe9154ba558d191bfac4382  statements/var-oscillator-midpoint-c2-dmom.lean
1557a141f723475265be912652ef8f2f3d4bcb52895aa62f5010ac0072b8f04f  statements/var-oscillator-rectangle-rule-c0-del.lean
d0cee6484721ee779af2d3439d7c194f3e9fec3dc4de4e9a05b15742ebf59872  statements/var-oscillator-symplectic-euler-map-c1-upd.lean
8ef051c67d7ced6fc5903aca208b3cb6c794558ce15edba90bbcd0ff56afb00f  statements/var-oscillator-symplectic-euler-map-c2-ord.lean
04ba4185559eceed459adf4730a6c49517c7d5f3d578eb43c11b1a4debf408fd  units.json
```
<!-- sha256 end -->

## Results (v2, 2026-12-14)

The ten referee runs are done (Codex and Claude, five bundles each, all valid, no reruns) and scored once. The held
files are now published here unchanged (`mutants/`, `mutate.py`, `v2/`, `tests/test_g1enc_referee_v2.py`; sha256 as
in PREREG.md section 9). Both referees: 28/28 mutants caught, 0/92 false alarms, kappa 1.0, bar PASS. On these
synthetic mutants the arm is at ceiling and does not separate the referees. The runs, scores, located files and the
report are in `results/` (`results/REPORT.md`; `results/reproduce.sh` re-runs the scoring calls on the published files
and diffs the output). The "staged, not run" notes above describe the state before the runs.

Arm 10.ii (natural errors, `arm-10ii/`): four registered runs, scored once; results and report in
`arm-10ii/results/REPORT.md` (one error family, 9 instances; counts only).
