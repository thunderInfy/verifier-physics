# Seeded-referee study: the answer key and the referee bundles

2026-12-17. PREREG.md section 15's "key committed" step: the answer key for every item the referee will see (main
run and ceiling pilot), and the bundles those items go out in. Nothing here runs a referee, a rater or B1.
`build_key.py` writes `key.json`, `briefs/<bundle id>.md` and `SHA256SUMS`, and the Report section below. `--check`
rebuilds them and compares bytes; `--stage DIR` writes the bundle folders outside the repository.

## Rule

This section was committed before the builder's first real run (PREREG section 15 asks for the rule before the key).
`key.json` records its sha256 (`rule.key_md_rule_sha256`: the text from the "## Rule" line to the line before
"## Report", trailing whitespace dropped, plus one newline).

**Inputs.** Only committed records, each pinned by sha256 in `build_key.py` (`INPUTS`), and the draw and faithful
files also by their own SHA256SUMS lines: `draw/plants.json`, `draw/truth.json`, `faithful/run/bases.json`,
`faithful/run/items.json`, `faithful/run/log/decisions.jsonl`, `bases/relabel-a1/labels.json`, `probe/v4/sites.json`,
`probe/v4/results.json`, `probe/key.py`, `referee-prompt.md`, and arm S's `references.json` and `store_units.json`
(fresh-writer harness data). No writer run's folder is read. The builder imports `probe/key.py` (`site`, `normalise`,
`SiteError`) and `harness/referee_bundles.py` (`render_unit`, `plan_bundle`, `bundle_brief`, `scan_bundle`,
`SIZE_LIMIT`, the common files) and copies neither.

**The pilot's 12 targets.** PREREG Amendment 3, computed again here and checked against the numbers it states: S2
counts O 46, C 39, D 20; quotas by largest remainder of 12 n_a / 105, ties O, C, D: 5 O, 5 C, 2 D. One pass over the
105 S2 plants in ascending sha256(SEED_P + "\npilot\n" + plant id), SEED_P = `seeded referee plants`; a plant is
taken if its atom's quota is not full and no plant of its base is taken yet. If the pass ends with a quota not full,
the key is not built. The 8 pilot faithful items are `faithful/run/items.json`'s `selection.pilot`. Every other plant
and faithful item is a main item.

**Items.** One record per item, main and pilot: item id, run (`main` or `pilot`), kind (`target` or `faithful`), base,
unit key, claim kind, cluster, spec file, the item text, and whether it begins with `¬` (after leading whitespace).
- Targets: atom; stratum `S2`, `S3` or `anchor` (plants.json's `stratum`; `anchor (outside the pool)` is written
  `anchor`); truth, label, category and truth key from `draw/truth.json`, whose row must agree with plants.json on
  every field both carry. Slot, planted term and slot text come from `key.site(base text, plant)` and must equal
  plants.json's. A plant whose `site` raises SiteError is listed with the error and gets no slot; if an S2 plant
  raises one, the key is not built. Every target whose (base text, plant text) is a plant of the probe rerun
  (`probe/v4/results.json`) must have the site `probe/v4/sites.json` gives that plant; any disagreement stops the build.
- Faithful items: family (`F1`..`F6` for a rewrite, `unmutated` for a U item); stratum `none`; truth `correct`.
  A rewrite's basis is its one decision record (`faithful/run/log/decisions.jsonl`, matched by item, base and
  site key) with reason `proved`, result true and statement equal to the item text; the key records its line and
  name. An unmutated item's text must be its base's text, and its basis is the base's label row (usable).
- The build stops if two item texts are byte-identical, if an item text is a store or reference statement (the
  `statement` and `source_statement` of every arm S reference), if a target's text is a base text, or if an item
  id occurs twice. Texts equal to a reference statement only after `key.normalise` are listed, not refused.

**Bundles.** Main items and pilot items are bundled separately: no bundle holds both. No bundle holds two variants
of one base (a base's unmutated text, its plants and its rewrites all count as variants).

- *Numbering.* Bundles are numbered 1, 2, ... : the pilot's first, then the main run's, continuing the numbers.
- *Drawn share.* Bundle number k has drawn target share s_k = 0.30 + 0.40 × int(h_k, 16) / 16^64, where h_k is the
  hex sha256 of SEED_R + "\n" + str(k) and SEED_R = `seeded referee bundles` (exact rational arithmetic).
- *Bundle count and sizes.* A run of N items whose base with the most items has M of them gets K = M bundles (no
  fewer can meet the variants rule), of sizes splitting N as evenly as possible (largest remainder of N / K, earlier
  bundles first on ties). If the run cannot be packed with K bundles (below), it is packed again with K + 1.
- *Allowed range.* A bundle of n items may hold between ceil(0.3 n) and floor(0.7 n) targets. Taking the run's
  bundles in number order, bundle j's allowed range is that interval narrowed so the targets still left after it
  fit the later bundles' intervals: low = max(ceil(0.3 n_j), T − Σ_{later} floor(0.7 n)), high = min(floor(0.7 n_j),
  T − Σ_{later} ceil(0.3 n)), with T the run's targets not yet placed. An empty range means K fails.
- *Share to count.* The drawn count is round(s_k × n), half up. The bundle holds the drawn count clamped to its
  allowed range, and n minus that many faithful items. So every bundle's realised share lies in 30-70%; it differs
  from the drawn share by rounding, and by the clamp only where the run's remaining targets leave no other choice
  (the run's own target share, not the draws, decides how often: main 121 of 221, pilot 12 of 20, both above the
  draws' mean of 0.5). The key records, for every bundle, the drawn share, the drawn count, the allowed range,
  whether the clamp moved the count, and the realised share.
- *Order key.* Item i of run r has order key sha256(SEED_R + "\n" + r + "/" + i) (PREREG-S section 10(a), this
  study's seed).
- *Filling one bundle.* Given the items left and the counts wanted (t targets, n − t faithful): one pass over the
  items left, sorted by how many items of their base are left (most first), then by ascending order key; an item is
  taken if its kind's count is not yet reached and no item of its base is in the bundle yet. The fill fails if a
  count is not reached, and then K fails. Bundles are filled in number order; the last one takes what is left.
- *Within a bundle* the files are in ascending order key.
- *Ids.* File ids and bundle ids are `referee_bundles`' rule with this study's SEED_R (PREREG-S section 10(b)): a
  file id is "s" + the six digits int(sha256(SEED_R + "\nfile\n" + run + "/" + item id + "\n" + salt), 16) mod 10^6,
  drawn over all items of both runs in ascending order key, salt 0, 1, ... until unused; a bundle id is "r" + six
  digits of sha256(SEED_R + "\nbundle\n" + the bundle's sorted file ids, one per line, + "\n" + salt), salt rising
  until it is no file id and no earlier bundle id. No id carries an item id, atom, kind or run.
- *Staged bytes.* Each bundle is `referee_bundles.plan_bundle` of its members: arm S's common files
  (`common/lib/PhysVerify/Scheme.lean`, the claim-kinds and spec-format excerpts, and `common/functions.md`, which
  must be the file the base writers were staged with: sha256 e5af8885... in `bases/STAGING.md`), one spec per item
  (`common/specs/<file id>.json`, the unit's spec as stage_writer writes it), one statement per item, and the brief
  (`referee-prompt.md` with the bundle's count and table). Every bundle must pass `scan_bundle` (PREREG-S section
  10(c)-(i)) and its size, every staged byte plus the brief, must be at most `SIZE_LIMIT` (300,000); else the build
  stops.
- *Stops.* The key is not built if any input differs from its pin, any check above fails, the pilot's pass leaves a
  quota unfilled, or no K up to N / 2 packs a run.

**Staging.** `--stage DIR` writes `DIR/<bundle id>/<path>` for every bundle, only if the committed files reproduce
byte for byte, DIR is new or empty, outside the repository, and its name holds no bundle id and no role word
(`referee_bundles.write_bundles`' rules). Briefs stay in `briefs/`; each staged folder is checked file by file against
`key.json`'s sha256s. Staged folders are never committed.

**How this rule came to be.** While the builder was being written, an earlier packing rule ran in memory, with no
file written: bundles of a fixed capacity at the drawn count until a fill failed, then "rest" bundles that took
whatever was left. Its rest bundles held 74-80% targets (pilot 8 of 10; main 17 of 23, twice). Section 11 says
every bundle's share is drawn from 30-70%, so that rule was replaced by the allowed-range clamp above before this
section was committed. The items, the pilot and the checks were not changed.

**What the key does not say.** It states no expected performance, and nothing in a bundle or brief says how many
items in it are wrong.

## Report

SHA256SUMS sha256: `e946ba9f16f68b50c07846f0e3326bee0162b863f9e2bf24cc12b4caf3a16cb9`

Written by `build_key.py --write` (2026-12-17); `--check` rebuilds it. Everything below is generated from `key.json`. SHA256SUMS lists every file of this folder but this one, whose report carries its sha256 above; `key.json` carries the sha256 of the Rule section (`rule.key_md_rule_sha256`).

### Counts

| | pilot | main |
|---|---:|---:|
| items | 20 | 221 |
| targets | 12 | 121 |
| faithful items | 8 | 100 |
| bases | 18 | 52 |
| bundles | 2 | 9 |
| targets, atom C | 5 | 34 |
| targets, atom D | 2 | 18 |
| targets, atom N | 0 | 15 |
| targets, atom O | 5 | 41 |
| targets, atom Q-a | 0 | 10 |
| targets, atom Q-b | 0 | 3 |
| targets, stratum S2 | 12 | 93 |
| targets, stratum S3 | 0 | 18 |
| targets, stratum anchor | 0 | 10 |
| S2 targets, atom C | 5 | 34 |
| S2 targets, atom D | 2 | 18 |
| S2 targets, atom O | 5 | 41 |
| faithful, family F1 | 1 | 5 |
| faithful, family F2 | 1 | 8 |
| faithful, family F3 | 2 | 11 |
| faithful, family F4 | 2 | 11 |
| faithful, family F5 | 0 | 8 |
| faithful, family F6 | 0 | 7 |
| faithful, family unmutated | 2 | 50 |
| leading `¬`, targets | 5 | 28 |
| leading `¬`, faithful | 2 | 25 |

### The pilot's 12 targets (Amendment 3)

S2 n {'O': 46, 'C': 39, 'D': 20}; quotas {'O': 5, 'C': 5, 'D': 2}. In pass order (ascending sha256(SEED_P + "\npilot\n" + id)):

| plant | atom | base |
|---|---|---|
| O21 | O | k1 w14 |
| D12 | D | k1 w18 |
| C11 | C | s2 w02 |
| O31 | O | k2 w18 |
| D16 | D | s2 w07 |
| O09 | O | s1 w08 |
| O17 | O | k3 w01 |
| O29 | O | s1 w10 |
| C06 | C | s1 w07 |
| C37 | C | k2 w17 |
| C35 | C | k2 w10 |
| C38 | C | k1 w16 |

The pass took its 12th plant at position 23 of 105; 11 plants before it were passed over (quota full or base already taken).

### Bundles

| # | id | run | units | targets | faithful | drawn share | drawn count | allowed | realised share | bytes |
|---:|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| 1 | r523051 | pilot | 10 | 5 | 5 | 0.384 | 4 | 5-7 | 0.500 | 45715 |
| 2 | r727260 | pilot | 10 | 7 | 3 | 0.351 | 4 | 7-7 | 0.700 | 46601 |
| 3 | r496990 | main | 25 | 12 | 13 | 0.480 | 12 | 8-17 | 0.480 | 81123 |
| 4 | r681579 | main | 25 | 10 | 15 | 0.389 | 10 | 8-17 | 0.400 | 78331 |
| 5 | r305801 | main | 25 | 13 | 12 | 0.506 | 13 | 8-17 | 0.520 | 84686 |
| 6 | r602703 | main | 25 | 8 | 17 | 0.326 | 8 | 8-17 | 0.320 | 83571 |
| 7 | r827362 | main | 25 | 15 | 10 | 0.587 | 15 | 14-17 | 0.600 | 79886 |
| 8 | r326891 | main | 24 | 15 | 9 | 0.500 | 12 | 15-16 | 0.625 | 80088 |
| 9 | r337196 | main | 24 | 16 | 8 | 0.671 | 16 | 16-16 | 0.667 | 83511 |
| 10 | r976563 | main | 24 | 16 | 8 | 0.316 | 8 | 16-16 | 0.667 | 79621 |
| 11 | r394155 | main | 24 | 16 | 8 | 0.302 | 7 | 16-16 | 0.667 | 83507 |

Every bundle's realised share lies in 30-70%. 5 of 11 bundles hold a count other than the drawn one (clamped to the allowed range): r523051 (4 drawn, 5 held), r727260 (4 drawn, 7 held), r326891 (12 drawn, 15 held), r976563 (8 drawn, 16 held), r394155 (7 drawn, 16 held). Largest bundle: 84686 bytes (limit 300000).

### Sites (probe/key.py `site`)

| atom | parameters | hypothesis | body | negation | none (SiteError) |
|---|---:|---:|---:|---:|---:|
| C | 0 | 0 | 39 | 0 | 0 |
| D | 0 | 20 | 0 | 0 | 0 |
| N | 0 | 0 | 2 | 13 | 0 |
| O | 0 | 0 | 46 | 0 | 0 |
| Q-a | 10 | 0 | 0 | 0 | 0 |
| Q-b | 0 | 0 | 0 | 3 | 0 |

Every target's site equals plants.json's (133 of 133); 15 targets match a probe rerun plant by (base text, plant text), and every one of those agrees with `probe/v4/sites.json`. Targets whose planted_term equals slot_text after normalisation (a referee's lean_term then matches only if it is that text; `probe/key.py`'s `catch`): 39.

### SiteErrors

None.

### Text checks

No two item texts are byte-identical, no item text is a store or reference statement, and no target text is a base text. Item texts equal to a reference statement after `key.normalise`: none.
