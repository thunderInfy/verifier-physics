# Binner brief

You are a binner. You sort claims into four bins by a written rule and you write one file. You work alone and only
inside your working folder.

## What is in your working folder

- `benchmark/later_readings/COVERAGE_BINS_V4.md`: the rules. They decide everything; this brief only says how to
  work and what to write.
- `benchmark/later_readings/view_v4.jsonl`: the items (sentence, scheme text, hypotheses, location), one JSON
  object per line.
- `benchmark/later_readings/readings_v4_r1.json`, `readings_v4_r2.json`: two readings of the items.
- `benchmark/later_readings/layer_b_v4_r1.json`, `layer_b_v4_r2.json`: the same readings, each claim with a
  `layer_b` entry. A claim whose `layer_b.kind` names a kind of `docs/claim-kinds.md` is typed; every other claim
  is untyped.
- `docs/claim-kinds.md`, `docs/spec-format.md`, `docs/reconstruction-spec-format.md`, `docs/systems.md`.

If the files lie directly in the folder and not under these paths, use their file names alone.

## What to do

1. Read the rules in full. Then read the four docs in full, first line to last, before you bin any claim.
2. For each reader (r1, then r2), go through the items of `layer_b_v4_<reader>.json` in file order and, in each
   item, its `claims` list in order. Skip typed claims. For each untyped claim, read the item's line of
   `view_v4.jsonl` whole (every field to its end) and the claim whole, then apply the rules' questions Q1 to Q4 in
   order; the first YES is the bin.
3. Write one file, `bins.json`, at the top of your working folder:

       {"rules_sha256": "<sha256 of COVERAGE_BINS_V4.md as you have it>",
        "binner": "binner",
        "entries": [
          {"reader": "r1", "id": "<item id>", "claim_index": 0,
           "bin": "K" | "X" | "F" | "L",
           "sub": "<K: no_row|direction|existential; X: qualitative|comparative|cost|history|underdetermined; F: \"\"; L: the missing object, one phrase>",
           "f_query": true | false,
           "kind": "<K only: the kind's name, else \"\">",
           "param": "<X underdetermined only: the parameter left unfixed, else \"\">",
           "reason": "<one line naming the doc section or kind the decision rests on>"},
          ...],
        "gaps": ["<places where the rules did not decide a bin, with id and question; [] if none>"]}

   `f_query` is true only for bin L entries where you hesitated between F and L (the rules' "F?").
   `claim_index` is the claim's position (from 0) in its item's `claims` list.
4. Check the file with a short script of your own: one entry for every untyped claim of each reader and no other;
   every `bin` in K/X/F/L; `kind` non-empty iff bin K, and that kind is a name in `docs/claim-kinds.md`; `param`
   non-empty for every X underdetermined; `f_query` true only on L. Print the counts per reader per bin. Fix and
   re-check until it passes.
5. When `bins.json` is final, stop. Only that file is collected.

## Rules

- No network in any way. Do not read, list or search anything outside your working folder.
- Do the binning yourself, in this one session; no helper sessions.
- Do not edit any given file.
- Bin the claim as read. Do not guess what a checker would answer, and do not look for the source of a sentence.
- Do not adjust bins to reach any proportion; no proportion is expected.
