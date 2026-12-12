# Published claims: dated corrections

Corrections to the files of stage 1 ([PREREG.md](PREREG.md)) and stage 1b ([ADDENDUM_1B_FV.md](ADDENDUM_1B_FV.md),
[ADDENDUM_1B_SSP.md](ADDENDUM_1B_SSP.md)) made after their readings were frozen. Each entry is dated (UTC) and is
never edited; a later correction is a new entry. PREREG.md, claims.json and SHA256SUMS are pinned by the entry
`benchmark/prereg/20261212T161342Z-published-claims-s1-prereg.md` and are not edited.

## 2026-12-12T21:14:13Z: candidate files trimmed to the quoting rule

The public candidate files were trimmed to the quoting rule after the readings were frozen (stage 1 at
2026-12-12T16:04:15Z, share FV at 2026-12-12T18:59:39Z, share SSP at 2026-12-12T19:08:11Z). The rule, for these
sources: quote only what the selection rule picks, with page numbers; the books are for reading and short citation
only, so no PDFs and no long excerpts in the public repository. What the selection rule picks is the run set, the
claims of claims.json, claims_1b_FV.json and claims_1b_SSP.json; their rows keep their one verbatim sentence (or
formula) with book, edition and page.

The trim changes no claim, id, reading, prediction, spec, scope decision or count. No checker was run. What changed:

- CANDIDATES.md, CANDIDATES_1B_FV.md, CANDIDATES_1B_SSP.md: every row that is not a run-set row keeps its number,
  page and verdict; its Sentence cell reads "(not quoted)" and its Reason cell gives a reason category (for an OUT or
  none row), the claim id (for "IN, not in run set", with the section and the claim kind it would use, a label added
  at the trim and not a reading) or the claim it restates ("IN, merged", "IN, duplicate"). The categories were
  assigned at the trim from the reasons written when the rows were collected. The headers' paragraphs on quoting
  now state this rule. Prose outside the tables that quoted or paraphrased sentences outside the run set (the
  conventions paragraphs, the lists of sentences read but not selected) now gives locations only.
- ADDENDUM_1B_FV.md section 5.5 (seven observations on sentences outside the run set) is replaced by one sentence; the
  readers' notes on printed text in its 5.4 and in CANDIDATES_1B_FV.md are kept privately with them; 5.4 keeps the
  transcription choices for the run-set specs. Section 4 states the rule; two quotes of merged sentences in 5.2 are
  removed. ADDENDUM_1B_SSP.md section 7: three observations on text no reading uses are replaced by one sentence;
  section 3 states the rule.

The pinned sha256 values are those of the untrimmed files, which are kept privately: CANDIDATES.md
`cf6f3067b3d0a8a691e35ccbf18b28547d81261ce895e976a18c226ad618a046` (SHA256SUMS), CANDIDATES_1B_FV.md
`329e3c59bd529f0876bfff79d9809359be03813c68becf65539fdeb5b600309a` (SHA256SUMS_1B_FV), CANDIDATES_1B_SSP.md
`d19091410b40828bb7bc9d851ef60e90705f702378c43ed3d734374ccc5e0715` and ADDENDUM_1B_SSP.md
`02730368f83af5a8908f4b8757a90cba5e17e09cebe5eef22c488e64471f19e9` (SHA256SUMS_1B_SSP). ADDENDUM_1B_FV.md was not
pinned; its untrimmed sha256 is `3cf59a5d0bd06fb6f0c0bba43e787f516bfcad4067dd8120100cc3a84b3a7a90`. The private
observations: share FV `4d99a1b1a7bb622c9d420703fbabd21f08de97368d8eef88bf68b1c9c0a5e0c4`, share SSP
`24590c178d969baa5b59e6d3781671e325972ea7fd1ae49b074c895d9a60203b`.

New sha256 of the trimmed files (also in [SHA256SUMS_TRIM](SHA256SUMS_TRIM), paths relative to this directory):

| File | sha256 (trimmed) |
|---|---|
| CANDIDATES.md | `0f1f05b1891c3a2db93504de02239fc4e962e5d185d4e3c2776abb614ca02223` |
| CANDIDATES_1B_FV.md | `9e75246e924030a1e655e3b58aacf37aa2aed851be38b19e0ec4b3aefa580d30` |
| CANDIDATES_1B_SSP.md | `27805be27b08f38ef9b26e1e4683e53bf632cfd17fd6fbad6e2411e5cb582eaa` |
| ADDENDUM_1B_FV.md | `9c060088e607b2d1692ac2e9baf377a12f61dcb113ff0e0e87b0c084911bcf93` |
| ADDENDUM_1B_SSP.md | `284ab0bf10df9a35b942721d6f28591f83d45109999035ca3ada04fd0eaf2d99` |

SHA256SUMS, SHA256SUMS_1B_FV and SHA256SUMS_1B_SSP are not edited, so `sha256sum -c` on them now reports the trimmed
files as changed, by design. The first line of each stage-2 command (PREREG.md section 5, ADDENDUM_1B_FV.md section
6, ADDENDUM_1B_SSP.md section 9) is replaced by these checks, from the repository root; all must pass:

```
(cd benchmark/published && grep -v '  CANDIDATES.md$' SHA256SUMS | sha256sum -c --quiet)
grep -v '  benchmark/published/CANDIDATES_1B_FV.md$' benchmark/published/SHA256SUMS_1B_FV | sha256sum -c --quiet
(cd benchmark/published && grep -v -e '  CANDIDATES_1B_SSP.md$' -e '  ADDENDUM_1B_SSP.md$' SHA256SUMS_1B_SSP | sha256sum -c --quiet)
(cd benchmark/published && sha256sum -c --quiet SHA256SUMS_TRIM)
```

A holder of the private untrimmed files can also check them against the original lines of the three files.
