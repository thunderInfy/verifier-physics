# Preregistration entries

benchmark/ARTIFACT_PREREG.md is frozen: its last line is the 2026-12-06 PREREG LAYOUT line. Every dated entry after
it (a PIN, AMEND, VALUE, AMENDMENT, RECORD, CORRECTION, ... line) is one file here. Two branches that each add an
entry add two different files, so they never conflict.

## Adding an entry

1. Create ONE new file `benchmark/prereg/<UTC timestamp>-<slug>.md`:
   - timestamp: when you write the entry, UTC, `YYYYMMDDTHHMMSSZ` (`date -u +%Y%m%dT%H%M%SZ`);
   - slug: lower-case letters, digits and single hyphens (`pin-seen-jsonl`, `amend-escape-blocked`).
2. Its first line is the entry in the old dated-line form, the date being the UTC date of the timestamp:
   ``- 2026-12-07 PIN `benchmark/artifacts/SEEN.jsonl` sha256 `<hex>`: <why>``. Write it exactly as you would have
   appended it to ARTIFACT_PREREG.md; the tests and tools parse it the same way. Further lines are allowed (indent
   them two spaces, as continuation lines were in the old file).
3. Commit the entry file alone. There is no index file to regenerate or commit.

The directory listing is the index: entries are the timestamped files, committed and never edited, in file-name order.
To print the table, `uv run python benchmark/prereg/index.py --stdout` (INDEX.md is not tracked).

Never edit, rename or delete an entry file once it is committed (tests/test_prereg_layout.py checks the git history:
each entry has exactly one commit, the one that adds it). To correct an entry, add a new entry that says so
(a CORRECTION or AMEND line), as before.

## Order

Entries are ordered by the dated lines of ARTIFACT_PREREG.md (in document order), then by file name: timestamp, ties
broken by slug. `benchmark/prereg/index.py` gives that order to every reader: `entries()` yields (name, text),
`lines()` every line, `text()` the lines as one text. Use them instead of reading ARTIFACT_PREREG.md when looking for
a dated line.

Do not write the commit id of a commit on your own branch into an entry (it changes on rebase); name files by sha256.
