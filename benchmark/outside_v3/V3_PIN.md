# Outside benchmark v3: pins

Fixed on 2026-11-28, at the start of phase A0, before any reading of v3.

The same readings are scored at both pins.

| pin | commit | Lean toolchain (`lean/lean-toolchain`) | Mathlib rev (`lean/lake-manifest.json`) | measured Lean run |
|---|---|---|---|---|
| OLD (the v3 freeze, before the Harten class kinds) | `52bcced6a365513c09d54a26b0115498319bfac6` | `leanprover/lean4:v4.30.0-rc1` | `f369f66ea08e49c46a2fffaceb6699e6bef11555` | `papers/scheme-claims/lean_measured_f09a5cb.json` |
| NEW (main at A0 start, with `tvd_monotone_class` and `tvd_limiter_class`) | `9dcb0f480d762497f697f9164177e133443803dc` | `leanprover/lean4:v4.30.0-rc1` | `f369f66ea08e49c46a2fffaceb6699e6bef11555` | `papers/scheme-claims/lean_measured_dcb4d09.json` |

Toolchain and Mathlib are the same at both pins, so a difference between the two scores comes from the checker,
not from Lean or Mathlib.

A store matches a pin when its `key` equals `measure_lean.lean_key(pin)`: the git tree ids of
`measure_lean.KEY_PATHS`, the toolchain and the Mathlib rev. Exactly one store matches each pin. The other stores
(`b2cafbe`, `d8fb00a`, `fee9d14`) differ from both pins in the trees of `lean` and `physverify/schemes`, and from
one of them also in `physverify/tools`.

## Items

`items.jsonl` (69 items, all held out) is the file frozen in commit `52bcced`, sha256
`2a2731446ba19be9ccf98878a20041673eed881e3b2d37aeb23a3d82cd1c4933`. It is not edited; corrections go to
`ERRATA.md`. `tests/test_outside_v3_pin.py` checks the hash against the blob at `52bcced` and that
`git diff 52bcced..HEAD -- benchmark/outside_v3/items.jsonl` is empty.

## Reader view

`strip_v3.py` writes `stripped.jsonl` (all 69 items; fields id, sentence, scheme, hypotheses (each with text,
location, standing), location, quantifier_kind only) and `subset_a2.txt` (12 items,
`int(sha256(id.encode("utf-8")).hexdigest(), 16) % 4 == 0`) for the reader-agreement pass. Readers see only
`stripped.jsonl`. They do not open `items.jsonl`, `ERRATA.md`, `FROZEN.md`, `README.md`, `SOURCES.md`,
`skipped.jsonl` or `known_false.jsonl`.

The subset by source: jiang_shu_1993_dg_cell_entropy 2, osher_chakravarthy_1983_entropy 2,
ranocha_etal_2020_rrk_entropy 2, shu_am257_notes 2, yee_1989_tvd_tm 2, shu_osher_1988_eno2 1,
yang_xiong_qiu_xu_2014_mpp_fv 1, perthame_shu_1993_positivity 0.

## Contamination search

**Result: no v3 source was found to have been read while building the checker or its specs. No item is marked
contaminated.** One source is cited from memory (below); results should show it in a sensitivity row.

### Cited from memory, not read: `osher_chakravarthy_1983_entropy`

The journal version of this source (Osher and Chakravarthy, SINUM 21 (1984)) is cited in the paper-style claims
benchmark, added 2026-11-26 in commits `59b277d` and `4b85c9e`:

- `benchmark/scheme-claims/claims.json:941`, claim C18: `"cite": "Osher and Chakravarthy (1984) SINUM 21 (as we
  recall the statement); LeVeque (2002) ch. 6"`, for "TVD schemes clip smooth extrema and drop to first order
  there".
- `benchmark/scheme-claims/GAPS.md:412`: "C18 reading 2 cites Osher and Chakravarthy (1984) for 'TVD schemes drop
  to first order at smooth extrema' from memory. The fact itself is standard (LeVeque 2002, ch. 6)."
- `benchmark/scheme-claims/GAPS.md:439`: listed under "Sources".

Nothing in the repo quotes the text or gives a page, equation or theorem number from it, and the commit says the
citation is from memory. It is not contaminated under rule 5 (read while building), but the same fact (first order
at smooth extrema) bears on v3 items, so phase B should add a labelled row with the 13
`osher_chakravarthy_1983_entropy` items removed.

### Same authors, different works (not contamination)

- `Jiang-Shu` / `jiang_shu_1995_weno` throughout README, DEV_RESULTS and the reconstruction specs: the WENO paper
  (v1 dev source), not `jiang_shu_1993_dg_cell_entropy`.
- `Harten, Engquist, Osher and Chakravarthy, J. Comput. Phys. 71 (1987)` in `benchmark/reconstruction/eno/*.json`
  (`source` field, commit `a764f2e`) and v1's `heoc_1986_eno3`: the ENO III paper, not
  `osher_chakravarthy_1983_entropy`.
- "Shu-Osher form" in `physverify/schemes/ssp.py`, `ssp_class.py`, `lean/PhysVerify/SSP.lean`, README: the
  standard name for the Runge-Kutta form from Part I of the ENO implementation papers. No file cites Part II
  (`shu_osher_1988_eno2`); `refs.bib` has only Engquist-Osher (1981) and Osher (1984) for Osher, and no Shu entry
  for these works.
- `Osher (1984)`, `osher_tadmor_1985_convergence`, `zhang_shu_2010_maxprinciple`, `zhang_shu_2011_survey`,
  `shu1997_icase_notes`: other works (v1 sources or the bibliography).
- "relaxation Runge-Kutta" in `papers/scheme-claims/v2_topic_table.tex:4` (commit `fdee577`) and v2: the v2 source
  arXiv:1905.09847, a different work from `ranocha_etal_2020_rrk_entropy` (arXiv:1905.09129).
- "Ketcheson" throughout v2, `tests/test_narrowing.py` and the SSP post-hoc notes: v2's `ketcheson_*` source, not
  this one. "Yang" in v1 (`skipped.jsonl:8`, `COVERAGE.md:67,82`): Yang's artificial compression cited by the WENO
  paper. "maximum principle preserving" in v1: `zhang_shu_2010_maxprinciple`.
- "Perthame" in v1 `tadmor_2003_acta:03`: a reference to Makridakis and Perthame (2003), inside a quoted
  justification.
- "cell entropy" in `benchmark/scheme-claims/*`, `papers/scheme-claims/main.tex` and v1/v2 items: the generic term,
  no citation of `jiang_shu_1993_dg_cell_entropy`.

### The Harten class work (`c12bcf1`, the w0109 job)

The commit cites Harten, Sweby, van Leer and the v1 dev items `barsukow_uzh_notes:09` and `mfa_oslo_notes:14`
only. No mention of Yee, Chakravarthy, AM257, the student typist or any v3 URL in its diff or message. This agrees
with the team's own check of the w0109 session log (2026-11-28): no Yee, Osher-Chakravarthy or AM257 mentions, no
web access, and every grep excluded `outside_v3`.

### Known non-content exposure (w0109)

w0109 ran a `git log --stat` that showed the freeze commit message ("69 held-out items from 8 sources") and the
`outside_v3` file names, with no item text and no source names; its brief also said that a v3 freeze existed. No
item is affected.

### What was searched

Terms (case-insensitive): the 8 source ids; first and other authors (Jiang, Shu, Osher, Ranocha, Sayyari, Dalcin,
Parsani, Ketcheson, Chakravarthy, Yee, Perthame, Yang, Xiong, Qiu, Xu, Klöckner); titles and topics ("cell entropy",
"relaxation Runge-Kutta", "relaxation RK", "maximum principle preserving", "MPP", "AM257", "course notes",
"TVD notes"); the URLs' identifiers (arXiv 1905.09129, 1404.4041, the five NTRS citation numbers, `andreask`).

Where, all excluding `benchmark/outside_v3/` itself:

- git log of main: commit messages (`--grep`) and diffs (`-G`), whole history.
- The working tree at `9dcb0f4`: all tracked files, including `benchmark/outside/DEV_RESULTS.md`, `papers/`, the
  v1 and v2 benchmark files, every spec under `schemes/`, `benchmark/` and `claims/`, `physverify/` and `lean/`.
- Tracked file and spec names.
- `research/`: the physics repo has none. The office's Parallel reports directory is outside this worker's
  sandbox and was not searched here.

Commit-message hits on the source names were only the v3 collection commits themselves (`5a2817a`, `91d90bb`,
`59973e1`, `505b65a`, `13cfaef`) and the same-author, different-work hits above.

Phase A0 itself (this file's author) saw the start of one item and `SOURCES.md` while setting up; it writes no
readings and runs no checker.

## Facts fixed before reading (the team, 2026-11-28)

- The 5 `shu_am257_notes` "at most first order" items are frozen FALSE on one counterexample (the exact shift at
  CFL 1). Scoring keeps the frozen values; phase B adds a labelled sensitivity row reading them as "nontrivial
  scheme" (giving TRUE). All 5 with-hypotheses FALSE values rest on that one counterexample, so v3's FALSE side is
  effectively one item: FALSE counts are never a headline.
- The 10 `yee_1989_tvd_tm` items are all UNSURE in the frozen values; they are reported apart.

## Readings commits

Recorded by phase B. Each is the last commit touching its file, and the file on main equals it byte for byte
(asserted by `run_v3.frozen_errors()` and `tests/test_outside_v3_scores.py`):

- `readings.json` (reader A1, all 69 items): `2fd0e96796370e47cc6e2036cd2c02ea6aec2cf9` (rebased from 8cbaacb).
- `readings_a2.json` (reader A2, the 12 items of subset_a2.txt): `8eeef01de59b67598c91ad0dc173472838051098`
  (rebased from 86179cc).

Spec translation, label check and SENSITIVITY.json, before the first checker run: `0a6f383`.

The verdict files record `translation_commit` = `0a6f383850ac11b14d0f7583b525ddeef247f266`, the hash before the
branch was rebased onto main. A rebase changes commit ids but not trees, so the translation commit is identified by
the git tree ids of its paths, read at `0a6f383` (also in `V3_PROVENANCE.json`):

- `benchmark/outside_v3/specs`: `e3a03b30456cac4bcd497a6047939a60060658a9`
- `benchmark/outside_v3/SENSITIVITY.json`: `553fc8596fad2be9c59cdcd5aae4dd542d55db39`

`tests/test_outside_v3_scores.py` finds the translation commit on the current history by its subject, asserts these
trees at it and at HEAD, and accepts a recorded `translation_commit` that is either that commit or `0a6f383`. The
readings commits above are on main already, so a rebase of the scoring branch leaves them unchanged.
