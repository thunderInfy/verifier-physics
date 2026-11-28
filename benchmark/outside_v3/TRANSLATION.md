# Outside benchmark v3: spec translation and label check (phase B, rule 3b)

The readers drafted specs but did not write them. Before any checker run, the scorer wrote them under `specs/`. The
translation, the states_sentence label check below and `SENSITIVITY.json` are committed on their own, before the
first checker run. `tests/test_outside_v3_scores.py` asserts that the specs at HEAD equal that commit byte for byte
and that the commit precedes the first commit holding a verdicts file.

## Who translated, and what they had seen

The translator is the phase-B scorer. It was not one of the blind readers. At translation time it had run no
checker on any v3 spec or reading. During this phase it read, of `benchmark/outside_v3/`, only `stripped.jsonl`
(the three read items `shu_am257_notes:02`, `:04`, `:09`, and the field names) and the two readings files. It did
not open `items.jsonl`, `FROZEN.md`, `README.md` or `V3_PIN.md`. We state as a confound what it had seen otherwise:

- its brief, which says that the 5 `shu_am257_notes` FALSE values rest on one counterexample (no ids), that the 10
  `yee_1989_tvd_tm` items are all UNSURE, and that the `osher_chakravarthy_1983_entropy` paper was cited from memory
  before the freeze;
- v2's scorer, translation and narrowing notes (`benchmark/outside_v2/run_v2.py`, `TRANSLATION.md`,
  `validate_specs.py`, `POSTHOC_NARROWING.md` up to its first table), the dev spec
  `benchmark/outside/specs/upwind-advection.json` that A2 reuses, `physverify/schemes/narrowing.py`, the
  interface of `physverify/schemes/harten_class.py` and the example class specs in `benchmark/classes/`.

The one draft is copied verbatim, so these reads could bear only on the label check, where no reading was relabelled.

## Validation

`validate_specs.py` is parse-only. For a class spec (no pde or scheme block) it parses each `tvd_monotone_class`
condition with `harten_class.parse_condition` and checks its variables against the class bounds (`lam, a_lo, a_hi,
b_lo, b_hi`); for a scheme spec it parses the expressions and checks the stencil names, as v2's validator. Every
named claim must exist (at this tree, which is NEW: `physverify/` equals 9dcb0f4). It also parses the dev spec A2
reuses, deep-merged with each of A2's overrides. It runs no check and no judge. Everything parses:

```
specs/three-point-monotone-flux-class.json parses
A2 shu_am257_notes:04 monotone_under_cfl: parses
A2 shu_am257_notes:04 consistent_order_p: parses
all specs parse
```

## Draft -> file

| draft (reader) | file | mapping |
|---|---|---|
| A1 `outside_v3/specs/three-point-monotone-flux-class.json` (readings.json `specs`) | `specs/three-point-monotone-flux-class.json` | verbatim (the draft's JSON, indent 1, as v2) |

Mapping choices:

- T1. Both of A1's readings (`shu_am257_notes:02` part 4 and `shu_am257_notes:09`) have `spec: null` with the same
  `spec_needed`, naming this path. Both map to this one file. A1 writes paths relative to `benchmark/`; the scorer
  resolves them so.
- T2. The draft has no `pde` or `scheme` block (a class spec, as `benchmark/classes/monotone-flux-class.json`). Its
  conditions use no class constant (no L1, L2): `a_lo >= 0, b_hi <= 0, lam >= 0, lam*(a_hi - b_lo) <= 1`, as A1 wrote
  them. The `name` string is kept as A1 wrote it.
- T3. A2 drafted no spec. Its one reading (`shu_am257_notes:04`) names the dev spec
  `benchmark/outside/specs/upwind-advection.json` (a path relative to the repository root) with two overrides,
  `{"claims": {"monotone_cfl": "1"}}` and `{"claims": {"consistent_order": 2}}`. The overrides are deep-merged by the
  scorer (rule 4) and nothing is written under `specs/a2/`, which therefore does not exist.

No spec is UNTRANSLATABLE, so there is no SPEC_ERROR from translation.

## states_sentence label check (rule 5, from stripped.jsonl and the readings only)

A reading marked `states_sentence: true` that visibly narrows (one scheme for a class, one value for all, part of
a sentence) is relabelled false here and listed as a reader-label error. No reading in either file is marked true.
Each reading marked false was checked as well:

- A1 `shu_am257_notes:02`: false, kept. It formalises part 4 (TVD) only and narrows Definition 8's stencil to three
  points.
- A1 `shu_am257_notes:09`: false, kept. It narrows the lemma's arbitrary increment coefficients to the flux
  difference quotients of a three-point scheme.
- A2 `shu_am257_notes:04`: false, kept. It narrows 'monotone schemes' to the upwind scheme for u_t + u_x = 0.

Relabels: none. After this commit no label changes.

## Sensitivity rows

`SENSITIVITY.json` holds the three sensitivity rows as rules over id prefixes, written without opening
`items.jsonl`: 'nontrivial' (every `shu_am257_notes:*` expected field whose frozen value is FALSE re-read as TRUE;
the team's count is 5 items), 'Yee apart' (every `yee_1989_tvd_tm:*` id) and 'without O-C' (every
`osher_chakravarthy_1983_entropy:*` id; 13). The scorer reads the rows only from that file and reports how many ids
each rule hit.

## Repairs after the first checker run

Only pure key-name typos may be repaired, each listed here as a diff. See V3_RESULTS.md, section "SPEC_ERROR and
syntax fixes".
