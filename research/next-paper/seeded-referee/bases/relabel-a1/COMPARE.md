# Seeded-referee bases: first labelling vs the relabel on the amended harness (PREREG.md Amendment 1)

Written by `../compare_a1.py`; do not edit. `uv run python research/next-paper/seeded-referee/bases/compare_a1.py --check` reproduces it byte for byte.

- First labelling: `bases/labels.json` etc., harness tree `babfdda317dd6f45c3ff6fd42daaceb1b54b81ce` (PREREG section 13), k2 and k3 split around their failing texts (`split_labels.py`).
- Relabel: `bases/relabel-a1/`, harness tree `4258cad3fc5a7dc751b6820d8dbd08e9705f4121` (the section 13 tree with `leanrun.py` reading Lean's coded error lines; `harness/CODED_ERRORS.md`), one batch per writer run, no split (`run_relabel_a1.sh`), same equiv.py default budget.

Inputs (sha256):

- `bases/labels.json` d7dbf6b8ddcb6f5080d3af12771a47120acc1f56aaae9ff029cab96d9e98ab59
- `bases/LABELS.md` 5853a3232d2313d899eb0d83461bef91dd52c0651b4cabb2fb2309ff101a8a10
- `bases/coverage.txt` 5b91315403185789837a896b2ba5a5e1c3179ec5a4a59046a1e54fb070bc372a
- `census/BASES.md` 907ec60265b36bf44eb0cf91eb100a1e36a2d70e681e74c42d75ed2697e60e51
- `bases/relabel-a1/labels.json` 6939afe6d38cc8d7baf112310a6c55f58341d7f843277fd5bfd154dfcb2036a2
- `bases/relabel-a1/LABELS.md` 57916fc85eff60cc65353dc268443c1df55394a81d8de9aab085fd029c168b69
- `bases/relabel-a1/coverage.txt` 4358043918cb234b4f87219a0ac021a8134d77ade95e551468a6881b12f02f8c
- `census/BASES-a1.md` 21ef0efc77f31f699245f58914b7083072b078f89cc0389b990ad17c81319cd2

## Clean tree

- First labelling: `git diff --quiet 2103544b797f0f31ebca26c582e5d5d9884afb73 8418adcb -- src lean`: exit 0, no difference.
- Relabel: `git diff --quiet 5698904ad02481e3fcb619dc50c0a7ad0f0838d4 HEAD -- src lean`, HEAD = the relabel's commit `5698904ad02481e3fcb619dc50c0a7ad0f0838d4` (every `lean/<run>/run.txt`): exit 0, no difference; `git rev-parse HEAD:research/next-paper/seeded-referee/harness` = `4258cad3fc5a7dc751b6820d8dbd08e9705f4121` (the amended tree).
- The repository has no `src/` directory: the Python package the harness imports is `physverify/` (Lean is called through `physverify/lean_backend.py`), so the same two diffs over `physverify lean`: first labelling exit 0, no difference; relabel exit 0, no difference.
- Local changes under `physverify/`, `lean/` and `harness/` when each relabel run started (`git status --porcelain`, run.txt): k1: 0, k2: 0, k3: 0, s1: 0, s2: 0.

## Label changes

6 of 77 unit keys changed label; 0 change(s) outside the 6 former HARNESS_ERROR texts.

| run | id | unit key | first labelling | relabel | cause |
|---|---|---|---|---|---|
| k2 | w02 | `schemes/broken-burgers-rusanov-wide-cfl.json #1` | HARNESS_ERROR | STRUCTURE_DIFFERS: StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ) | the old reader's BatchFailed (coded-only elaboration errors of N1's rewrite, no axiom report; `harness/CODED_ERRORS.md` class B); the fixed reader reads the coded lines, the rewrite is uncertified, the raw text decides: the same half-lifted N1 rewrite as the 5 earlier 'ℝ vs (Fin 1 → ℝ)' texts |
| k2 | w03 | `benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}] #1` | HARNESS_ERROR | STRUCTURE_DIFFERS: StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ) | the old reader's BatchFailed (coded-only elaboration errors of N1's rewrite, no axiom report; `harness/CODED_ERRORS.md` class B); the fixed reader reads the coded lines, the rewrite is uncertified, the raw text decides: the same half-lifted N1 rewrite as the 5 earlier 'ℝ vs (Fin 1 → ℝ)' texts |
| k2 | w12 | `benchmark/scheme-claims ["specs/advection-ftcs.json", {}] #1` | HARNESS_ERROR | STRUCTURE_DIFFERS: StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ) | the old reader's BatchFailed (coded-only elaboration errors of N1's rewrite, no axiom report; `harness/CODED_ERRORS.md` class B); the fixed reader reads the coded lines, the rewrite is uncertified, the raw text decides: the same half-lifted N1 rewrite as the 5 earlier 'ℝ vs (Fin 1 → ℝ)' texts |
| k2 | w15 | `schemes/limiters/broken-advection-minmod-monotone.json #1` | HARNESS_ERROR | STRUCTURE_DIFFERS: StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ) | the old reader's BatchFailed (coded-only elaboration errors of N1's rewrite, no axiom report; `harness/CODED_ERRORS.md` class B); the fixed reader reads the coded lines, the rewrite is uncertified, the raw text decides: the same half-lifted N1 rewrite as the 5 earlier 'ℝ vs (Fin 1 → ℝ)' texts |
| k3 | w03 | `schemes/limiters/broken-advection-lw-flux-form-tvd.json #1` | HARNESS_ERROR | STRUCTURE_DIFFERS: StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ) | the old reader's BatchFailed (coded-only elaboration errors of N1's rewrite, no axiom report; `harness/CODED_ERRORS.md` class B); the fixed reader reads the coded lines, the rewrite is uncertified, the raw text decides: the same half-lifted N1 rewrite as the 5 earlier 'ℝ vs (Fin 1 → ℝ)' texts |
| k3 | w14 | `schemes/broken-advection-ftcs.json #1` | HARNESS_ERROR | STRUCTURE_DIFFERS: StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ) | the old reader's BatchFailed (coded-only elaboration errors of N1's rewrite, no axiom report; `harness/CODED_ERRORS.md` class B); the fixed reader reads the coded lines, the rewrite is uncertified, the raw text decides: the same half-lifted N1 rewrite as the 5 earlier 'ℝ vs (Fin 1 → ℝ)' texts |

Same label, other field changed (equiv outcome or detail): 0.

## Lean records (equiv.json and the errors log, per writer run)

Common unit records are compared as written and with the batch's unit index masked (`n1_u013` and `n1_u017` name the same certificate in batches of different composition). Silent rejections: errors-log entries `no error inside the declaration (rejected for its axioms)` (a rejected theorem with no error line the reader saw); coded lines: errors-log lines with `error(lean.`.

| run | equiv.json | errors log | unit records old / new | common records differing | ... beyond the unit index | silent rejections old -> new | coded lines old -> new |
|---|---|---|---:|---:|---:|---:|---:|
| k1 | byte-identical | byte-identical | 19 / 19 | 0 | 0 | 0 -> 0 | 0 -> 0 |
| k2 | differs | differs | 15 / 19 | 8 | 0 | 9 -> 0 | 0 -> 121 |
| k3 | differs | differs | 17 / 19 | 8 | 0 | 6 -> 0 | 0 -> 75 |
| s1 | byte-identical | byte-identical | 10 / 10 | 0 | 0 | 0 -> 0 | 0 -> 0 |
| s2 | byte-identical | byte-identical | 10 / 10 | 0 | 0 | 0 -> 0 | 0 -> 0 |

The first labelling's k2 and k3 records cover their main (split) batch only: the texts set aside failed alone and left no record. The relabel's extra unit records are those texts. The 15 old silent rejections are the 5 earlier 'ℝ vs (Fin 1 → ℝ)' texts' rewritten-plan theorems, 3 each (`elab_u<i>n`, `fnf_u<i>n`, `fbt_u<i>n`): Lean recovered with a `sorryAx` declaration, so each was rejected for its axioms with no error line the old reader could see. The fixed reader reads their coded lines (an ordinary ELAB rejection); the verdicts are the same.

## Counts

Labels per unit key:

| label | first labelling | relabel | change |
|---|---:|---:|---:|
| HARNESS_ERROR | 6 | 0 | -6 |
| LC-PROVED | 31 | 31 | 0 |
| LC-UNDECIDED | 2 | 2 | 0 |
| MATCH | 22 | 22 | 0 |
| MISMATCH | 1 | 1 | 0 |
| POLE-ONLY | 5 | 5 | 0 |
| STRUCTURE_DIFFERS | 9 | 15 | +6 |
| UNDECIDED | 1 | 1 | 0 |
| all | 77 | 77 | +0 |

Texts by class (a text's class is the least usable of its keys'):

| class | first labelling | relabel | change |
|---|---:|---:|---:|
| usable | 52 | 52 | 0 |
| faithful only | 0 | 0 | 0 |
| natural error | 1 | 1 | 0 |
| dropped | 23 | 23 | 0 |
| all | 76 | 76 | +0 |

Labels per unit key, by writer run (first labelling -> relabel, changed cells only):

| run | keys | changed | first labelling | relabel |
|---|---:|---:|---|---|
| k1 | 19 | 0 | - | - |
| k2 | 19 | 4 | HARNESS_ERROR 4, STRUCTURE_DIFFERS 3 | HARNESS_ERROR 0, STRUCTURE_DIFFERS 7 |
| k3 | 19 | 2 | HARNESS_ERROR 2, STRUCTURE_DIFFERS 3 | HARNESS_ERROR 0, STRUCTURE_DIFFERS 5 |
| s1 | 10 | 0 | - | - |
| s2 | 10 | 0 | - | - |

Texts by claim kind and class (usable / faithful only / natural error / dropped):

| claim kind | first labelling | relabel |
|---|---|---|
| conservative | 11 / 0 / 0 / 11 | 11 / 0 / 0 / 11 |
| consistent | 20 / 0 / 0 / 2 | 20 / 0 / 0 / 2 |
| entropy_stable_tadmor | 2 / 0 / 1 / 0 | 2 / 0 / 1 / 0 |
| local_max_principle_under_cfl | 4 / 0 / 0 / 0 | 4 / 0 / 0 / 0 |
| monotone_under_cfl | 1 / 0 / 0 / 5 | 1 / 0 / 0 / 5 |
| positive_under_cfl | 8 / 0 / 0 / 4 | 8 / 0 / 0 / 4 |
| tvd_under_cfl | 6 / 0 / 0 / 1 | 6 / 0 / 0 / 1 |

| | first labelling | relabel |
|---|---:|---:|
| usable bases (texts) | 52 | 52 |
| eligible bases for the faithful constraint (usable + BINDER-ORDER) | 52 | 52 |
| draw clusters with a plantable base | 50 of 73 | 50 of 73 |
| HARNESS_ERROR labels (unit keys) | 6 | 0 |

## Census gate, per atom (census/BASES.md vs census/BASES-a1.md, section 8; non-binding quotas)

| atom | role | m_a first | m_a relabel | slot ceiling first | slot ceiling relabel | m_a >= 10 (relabel) |
|---|---|---:|---:|---:|---:|---|
| O | confirmatory | 25 | 25 | 52 | 52 | yes |
| C | confirmatory | 41 | 41 | 79 | 79 | yes |
| D (range arm, VERIFIED bases) | confirmatory | 8 | 8 | 20 | 20 | no |
| D (D-mono c -> c/2 arm) | confirmatory, part of D | 0 | 0 | 0 | 0 | no |
| D (both arms: m_D) | confirmatory | 8 | 8 | 20 | 20 | no |
| Q-b | confirmatory | 3 | 3 | 3 | 3 | no |
| N | confirmatory | 13 | 13 | 15 | 15 | yes |
| Q-a | anchor, outside the pool | 8 | 8 | 10 | 10 | no |

## The N1 limitation in the relabel

Unit keys labelled STRUCTURE_DIFFERS with `bound variable type: ℝ vs ((Fin 1) → ℝ)` in the relabel: 11 (expected 11: the 6 former HARNESS_ERROR texts and the 5 the first labelling already gave this label).

- k2 w02 cl26 conservative: `schemes/broken-burgers-rusanov-wide-cfl.json #1` (first labelling: HARNESS_ERROR)
- k2 w03 cl29 conservative: `benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}] #1` (first labelling: HARNESS_ERROR)
- k2 w06 cl21 conservative: `schemes/broken-advection-inconsistent-flux.json #1` (already this label in the first labelling)
- k2 w11 cl33 conservative: `schemes/burgers-engquist-osher.json #1` (already this label in the first labelling)
- k2 w12 cl25 conservative: `benchmark/scheme-claims ["specs/advection-ftcs.json", {}] #1` (first labelling: HARNESS_ERROR)
- k2 w13 cl23 conservative: `schemes/broken-advection-lax-wendroff-monotone.json #1` (already this label in the first labelling)
- k2 w15 cl24 conservative: `schemes/limiters/broken-advection-minmod-monotone.json #1` (first labelling: HARNESS_ERROR)
- k3 w03 cl32 conservative: `schemes/limiters/broken-advection-lw-flux-form-tvd.json #1` (first labelling: HARNESS_ERROR)
- k3 w13 cl27 conservative: `schemes/broken-burgers-roe-no-entropy-fix.json #1` (already this label in the first labelling)
- k3 w14 cl16 conservative: `schemes/broken-advection-ftcs.json #1` (first labelling: HARNESS_ERROR)
- k3 w18 cl22 conservative: `schemes/broken-burgers-nonconservative.json #0` (already this label in the first labelling)

## Probe and controls (old reader): coded-line check

The v4 probe (`probe/v4/`, harness tree df1b2fc7, whose `leanrun.py` is byte-identical to the section 13 tree's) and the v4 controls (`harness/controls-v4/`) ran on the old reader. Neither kept Lean's raw output: `probe/v4/lean/` and `harness/controls-v4/` hold equiv records, leanrun's parsed error logs and the probe's truth records only. A grep for `error(lean.` there finds nothing by construction (the old reader dropped coded lines from the parsed logs), so we use the PROXY: a rejection with zero parsed error lines (leanrun logs it as `no error inside the declaration (rejected for its axioms)`; for the truth records also a rejected obligation with no errors entry), which is what a theorem with only coded errors and a `sorryAx` axiom report leaves, plus any batch that failed as a whole (BatchFailed / "did not reach", which a coded-only theorem with no axiom report causes). All counts below are proxy counts.

| file | what it keeps | rejections listed | silent rejections (proxy) | parsed coded lines | failed batches / units |
|---|---|---:|---:|---:|---:|
| `probe/v4/lean/labels-C-errors.json` | equiv errors log (labels) | 42 | 0 | 0 | - |
| `probe/v4/lean/labels-D-2N-errors.json` | equiv errors log (labels) | 2 | 0 | 0 | - |
| `probe/v4/lean/labels-D-errors.json` | equiv errors log (labels) | 19 | 0 | 0 | - |
| `probe/v4/lean/labels-D-mono-errors.json` | equiv errors log (labels) | 5 | 0 | 0 | - |
| `probe/v4/lean/labels-N-errors.json` | equiv errors log (labels) | 29 | 0 | 0 | - |
| `probe/v4/lean/labels-O-errors.json` | equiv errors log (labels) | 41 | 0 | 0 | - |
| `probe/v4/lean/labels-Q-a-errors.json` | equiv errors log (labels) | 0 | 0 | 0 | - |
| `probe/v4/lean/labels-Q-b-errors.json` | equiv errors log (labels) | 0 | 0 | 0 | - |
| `probe/v4/lean/labels-C.json` | equiv records (labels), 8 units | - | - | - | 0 |
| `probe/v4/lean/labels-D-2N.json` | equiv records (labels), 1 units | - | - | - | 0 |
| `probe/v4/lean/labels-D-mono.json` | equiv records (labels), 4 units | - | - | - | 0 |
| `probe/v4/lean/labels-D.json` | equiv records (labels), 8 units | - | - | - | 0 |
| `probe/v4/lean/labels-N.json` | equiv records (labels), 8 units | - | - | - | 0 |
| `probe/v4/lean/labels-O.json` | equiv records (labels), 8 units | - | - | - | 0 |
| `probe/v4/lean/labels-Q-a.json` | equiv records (labels), 6 units | - | - | - | 0 |
| `probe/v4/lean/labels-Q-b.json` | equiv records (labels), 4 units | - | - | - | 0 |
| `probe/v4/lean/truth-C.json` | truth batches, 42 entries, per-obligation errors | 39 | 0 | 0 | 0 |
| `probe/v4/lean/truth-D-mono.json` | truth batches, 8 entries, per-obligation errors | 0 | 0 | 0 | 0 |
| `probe/v4/lean/truth-D.json` | truth batches, 9 entries, per-obligation errors | 0 | 0 | 0 | 0 |
| `probe/v4/lean/truth-N.json` | truth batches, 19 entries, per-obligation errors | 9 | 0 | 0 | 0 |
| `probe/v4/lean/truth-O.json` | truth batches, 114 entries, per-obligation errors | 112 | 0 | 0 | 0 |
| `probe/v4/lean/truth-Q-a.json` | truth batches, 3 entries, per-obligation errors | 0 | 0 | 0 | 0 |
| `probe/v4/lean/truth-Q-b.json` | truth batches, 6 entries, per-obligation errors | 0 | 0 | 0 | 0 |
| `harness/controls-v4/c1_errors.json` | equiv errors log (control) | 78 | 0 | 0 | 0 |
| `harness/controls-v4/c1_errors_2N.json` | equiv errors log (control) | 78 | 0 | 0 | 0 |
| `harness/controls-v4/c2_errors.json` | equiv errors log (control) | 44 | 0 | 0 | 0 |
| `harness/controls-v4/c2_errors_2N.json` | equiv errors log (control) | 44 | 0 | 0 | 0 |
| `harness/controls-v4/c3_errors.json` | equiv errors log (control) | 81 | 0 | 0 | 0 |
| `harness/controls-v4/c3_errors_2N.json` | equiv errors log (control) | 81 | 0 | 0 | 0 |
| `harness/controls-v4/c4_errors.json` | equiv errors log (control) | 1 | 0 | 0 | 0 |
| `harness/controls-v4/c4_errors_2N.json` | equiv errors log (control) | 1 | 0 | 0 | 0 |
| `harness/controls-v4/c5_errors.json` | equiv errors log (control) | 2 | 0 | 0 | 0 |
| `harness/controls-v4/c5_errors_2N.json` | equiv errors log (control) | 2 | 0 | 0 | 0 |
| `harness/controls-v4/d1_errors.json` | equiv errors log (control) | 80 | 0 | 0 | 0 |
| `harness/controls-v4/d1_errors_2N.json` | equiv errors log (control) | 80 | 0 | 0 | 0 |
| `harness/controls-v4/c3-polarity-check/demo/equiv.json` | equiv records only (no errors log kept) | - | - | - | 0 |
| `harness/controls-v4/c3-polarity-check/demo/equiv_2N.json` | equiv records only (no errors log kept) | - | - | - | 0 |
| `harness/controls-v4/c3-polarity-check/c3_equiv.json` | equiv records only (no errors log kept) | - | - | - | 0 |
| `harness/controls-v4/c3-polarity-check/c3_equiv_2N.json` | equiv records only (no errors log kept) | - | - | - | 0 |

Totals: 0 silent rejections, 0 failed batches or BATCH-FAILED units, 0 coded lines. Plain-text search of all 80 files under `probe/v4/lean/` and `harness/controls-v4/`: `error(lean.` 0, `BatchFailed` 0, `did not reach` 0. A committed `equiv.json` is itself a completed run (equiv.py writes nothing when a batch fails), so the c3 polarity check's equiv-only files cannot hide a failed batch; they kept no errors log, so silent rejections there cannot be counted.

No hit: no probe or control obligation shows the signature the reader fix could change.

Direction. The old reader could not produce a false PROVED. The verdict of each theorem is computed in `physverify/lean_backend.py` `check_batch` (lines 132-139; the file is byte-identical, sha256 `f17b3d4a9624d69485022974e42a7896155651acff9616aa526951403ebdbb87`, at the probe's run commit (main's id e09e53d2 for the ran_on_commit of `probe/v4/lean/`, rebased by the merge gate), the controls' 1b138c98, the first labelling's 8418adcb and the fix commit 5698904a): any line matching `:\d+:\d+: error` inside the theorem's lines rejects it, and that pattern matches coded lines (`error(lean.…)` begins with `error`); a theorem is also rejected unless its own `#print axioms` report exists and lists only the standard axioms (an elaboration error that Lean recovers from leaves `sorryAx`). `harness/leanrun.py` `run` only copies that verdict (line 57, `out[name] = r.ok`, the same line in the old and the amended tree); its error reader `_own_errors` decides only whether a rejected theorem (`not r.ok`) with no error line of its own and no axiom report fails the batch (lines 54-56, BatchFailed), and what the errors log says. So the bug yields only a silent rejection (axiom report present) or a whole-batch "did not reach" (no report): a hit can change a rejection's class or fail a batch, never make a proof.
