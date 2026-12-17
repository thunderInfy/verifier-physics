# B0: the naive normalise-and-diff floor

B0_SHA = `52ea1450c8d4a85447e93f0d7fbaf58fe4c11ffd3b8979567058d4b3faab143b` (sha256 of `b0.py`)

B0 flags every textual difference between a statement and its reference that `normalise` does not undo. A faithful
rewrite (renamed bound variables, reordered terms, another spelling of the same number) is therefore flagged by
construction, and B0's false-alarm row is a property of this definition, not a finding about the statements.

In the same way, a unit whose statement and reference differ in whether they carry the second (side) definition,
`_statement_2`, is flagged by construction, and it is located or not by the definitions both sides share. B0's flag on
such a unit can reflect the writer's side theorem rather than the plant. That is the definition, not a finding.
The clause exists for generality; in the main bundles no unit carries a side definition on either side (221
reference files, all staged statements: 0).

B0 is a floor. It is never tested against anything, and no claim of the study rests on it.

## The definition

**B0-1. What it diffs against.** Each unit's statement is diffed against `REFDIR/<tag>.lean`, the same reference
files that reference-mode B1 reads. A diff needs two Lean texts; the spec is JSON, not Lean; and the reference is the
study's own statement of the claim. B0 therefore has information the rater does not have (the rater sees the spec,
not the reference). Since B0 is a floor and is never tested, no claim needs the two to have the same information.

**Input.** The statement text of both files is read by b1.py's own reader, `read_file` in `../b1/author/b1.py`,
imported (not copied): the text before the first `-/` (the header) is dropped, the claim kind is read from it, and the
right-hand side of each `def …_statement : Prop :=` and `def …_statement_2 : Prop :=` in part 1 (one or two of them)
is taken, with its ends stripped. Nothing else is cleaned. `read_file` returns the texts only, so b0.py applies its
header split, part-1 section and definition regex again, verbatim except that the `_2` suffix is a group, and gives
each definition its role: role 1 is the `_statement` definition, role 2 the `_statement_2` one (a writer's side
theorem, such as the square-root arguments being `≥ 0`). It checks that it found the same texts as `read_file`. A side
has a role if it has that definition. Two definitions of the same role make the file unread (see Errors). Role 2 is
compared because reference-mode B1 reads it, and B0 must not miss an edit there.

**B0-2. Normaliser.** The only normaliser is `normalise` from `../probe/key.py`, imported: the key's nine ASCII
aliases replaced by their Unicode tokens, whitespace runs collapsed, ends stripped.

**B0-3. Verdict.** `match` iff the statement and the reference have the same set of roles and, for each role,
`normalise(statement definition) == normalise(reference definition)`. Anything else is `mismatch`, including a role
that only one side has. B0 never says `unclear`.

**B0-4. Issue.** A unit has at most one issue, and only on a mismatch. B0 goes through the roles both sides have, role
1 then role 2, takes the first whose normalised texts differ, and applies these rules to that pair only:

1. If exactly one of the two normalised texts begins with `¬`, the issue's slot is `negation` (its `lean_term` is the
   normalised statement definition; the catch rule has no term test for this slot).
2. Otherwise B0 calls `key.site(base_text, plant)` with `base_text` the normalised reference definition and `plant`
   the normalised statement definition (site takes a plant's text as a plain string). The issue's slot is the site's
   `slot`, and its `lean_term` is the site's `planted_term`.
3. If site raises one of the key's declared failures, the unit is `mismatch` with `issues: []`, and `notes` gives the
   exception's type and message. These are, by name: `key.SiteError` (an edit spanning two parts of the split, no
   changed token), leanterm's `ParseError` and `Undecidable`, and structure's `StructureError` and `PolarityError`
   (a text the key's parsers cannot read; an unparseable statement raises `ParseError`). Any other exception is a bug
   and stops b0.py. The collector counts a crash as a study error, not a verdict.

If the located pair is role 2, `notes` says "Located in the second statement definition." Otherwise `notes` is empty
when an issue is located. If every shared role is equal and the mismatch comes only from a role that one side lacks,
the unit is `mismatch` with no issue, and `notes` names it ("The statement has a second definition the reference
lacks." or "The reference has a second definition the statement lacks.").

There is no other fallback and no heuristic.

`site` is the entry point because it is the key's own function from a (base, plant) pair of texts to the planted
slot and term, the same function key/build_key.py uses to compute the answer key's sites. The reference plays the
base and the statement plays the plant. Both are normalised before the call: site diffs tokens, and `<=` and `≤` are
different tokens, so unnormalised input would count differences that B0-3 has already ruled equal.

**Ordering.** The negation check comes first. If the leading `¬` differs and the statement also has another edit,
the single issue is the negation one and the other edit is not located. That follows from the definition and is not
a defect. Likewise, if role 1 differs, an edit in role 2 is not located.

**Errors.** A missing or unreadable reference file stops b0.py (the study's own files must be readable). A statement
file that b1.py's reader rejects (no header, no statement definition, more than two), or that has two definitions of
the same role, makes its unit a `mismatch` with no issue and the reason in `notes`. Its `kind` is then taken from the
reference.

**B0-5. Output.** b1.py's JSON, laid out the same way: `{"units": [...], "overall_notes": []}`, one unit per statement
file in tag order with `tag`, `spec`, `kind`, `encoding`, `meaning`, `verdict`, `issues`, `notes`, written with
`ensure_ascii=False, indent=1` and a final newline. B0 does not tell encoding from meaning, so both fields carry the
verdict. An issue has `part: "meaning"`, `severity: "wrong claim"`, a fixed `what`, empty quotes and
`site: {slot, lean_term}`. `scoring/score_items.py` scores it unchanged. Runs are deterministic: the same input gives
byte-identical output.

**B0-6. Provenance.** B0 is model-free and deterministic. PREREG section 15's clean-room rule covers model sessions,
so B0 runs outside the clean room. Its provenance instead: the collector runs it twice per bundle and requires the
two outputs to be byte-identical, and records the python version, b0.py's sha256 (B0_SHA above, checked against the
file) and the REFDIR's `REFS.SHA256SUMS`.

## How to run

```
python3 -I research/next-paper/seeded-referee/b0/b0.py BUNDLE --reference REFDIR [--out FILE]
```

Stdlib only, plus what `probe/key.py` and `b1/author/b1.py` import. Without `--out` the JSON goes to stdout.

## Tests

`tests/test_seeded_b0.py` uses synthetic inputs only. It builds a bundle and a reference dir from the twelve example
pairs with tests/test_seeded_b1_author.py's `build` and `statement_file` (the B1 brief's file layout; stage_b1.py stages
common/ and examples/ and has no statement writer), runs b0.py twice and checks that the outputs are byte-identical,
use b1's schema, and match the table below. It also checks: identical text; text identical after `normalise` only; one
numeral changed in the body (the site equals `key.site` called directly, and the issue is caught by `key.catch`,
`key.catch_unit` and score_items' `score_item`); a dropped leading `¬`; a two-part edit; an unparseable statement
(site raises leanterm's `ParseError`); another exception inside the key (`K.site` patched to raise `KeyError`:
`compare` raises it); a dropped `¬` plus a changed numeral (one issue, slot negation); header lines stripped; and
B0_SHA. In the header layout of the B1 brief, with a part 2 whose `_statement_2` the reader ignores, it checks the
pairing by role: both sides with two definitions, role 2 differing by one numeral (one issue from role 2, noted);
role 2 on the statement only, role 1 equal (no issue, noted); the same with role 1 differing by one numeral (one issue
from role 1); role 2 on the reference only (no issue, noted); both roles equal after `normalise`, the statement listing
role 2 first (match); and two definitions of the same role (unread).

B0 was run on the 9 main bundles, twice each, byte-identical (`runs/main/`, PROVENANCE.json); it was not run on any
pilot bundle.

## The twelve example pairs

The example's own verdict is in brackets. Long planted terms are abbreviated here; the test checks them against
`key.site`.

| pair | example | B0 verdict | slot | lean_term |
|---|---|---|---|---|
| e01 | match (bound names renamed) | mismatch | none | none (site: the edit spans body, hypothesis, parameters) |
| e02 | match | mismatch | none | none (site: the edit spans body, parameters) |
| e03 | match | mismatch | body | the whole `MonotoneOn3 …` conclusion |
| e04 | match | mismatch | body | the whole `MonotoneOn3 …` conclusion |
| e05 | match | mismatch | body | the whole `PhysVerify.Scheme.MonotoneOn3 …` conclusion |
| e06 | mismatch, body | mismatch | body | `(up1 + u0)` |
| e07 | mismatch, body | mismatch | body | `up1` |
| e08 | mismatch, body | mismatch | body | the `MonotoneOn3` domain `0 ≤ … ∧ 0 ≤ …` |
| e09 | mismatch, hypothesis | mismatch | hypothesis | `lam < 1` |
| e10 | mismatch, negation | mismatch | negation | the normalised statement |
| e11 | mismatch, parameters | mismatch | body | `ℚ` |
| e12 | mismatch, body | mismatch | body | `3` |

The five faithful rewrites (e01-e05) are all flagged, as the definition says they will be. On e11, the key's site
puts a change of type in the unparenthesised binder `∀ lam : ℚ,` in `body`. That is the key's slot for this pair,
and B0 reports it unchanged.
