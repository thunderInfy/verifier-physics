# B1: the clean-room statement checker

`b1.py` is the B1 baseline of `../../PREREG.md`: a deterministic Python program (standard library only) that reads a
bundle of Lean statements and decides, for each, whether it says what its spec claims for the named claim kind
(`match`, `mismatch` or `unclear`), with the site of each difference. It was written blind in a clean room from the
brief `../brief-b1-cleanroom.md` (filled with the referee prompt), the four staged `common/` files and the twelve
example pairs in `../examples/` (`../STAGE.md`). It is committed byte for byte and must not be edited.

B1_SHA = `03117f5189eb74202227302d9db1e21fb73646e24bf2bd732022cd8cf04c277e` (sha256 of `b1.py`)

## Provenance

| | |
|---|---|
| clean-room worker | w1491 |
| engine | Codex CLI 0.177.3 (`codex exec`), web search off |
| model, effort | gpt-6.3-astra, high |
| brief sha256 | `900d1f676178d7bd937679925aa9210b7d494ca33e406e9c2cbe76af76ad82d6` (equals `../STAGE.md`'s staged brief) |
| main at staging | `2cee8bd996a3fa848b5cf4d4d1f7ee2a5debab90` |
| run | 2026-12-16 02:47:11Z to 03:01:48Z, 36 tool calls |
| output sha256 | as B1_SHA |

`audit.txt` is the office's audit of the run, unchanged: one call names a path outside `/work` (a fragment `/f` in a
`/tmp` helper script, call 14), none uses the network. `b1.py.clean.json` is the manifest in the public form the
office's save-as step writes (team instead of the spawning agent, no prompt text but its sha256, home and clean-room
paths shortened); the office wrote it but could not commit it (`research/` is gitignored), and it is copied here
unchanged. The raw manifest stays outside the repository: its `owner` field holds a name this repository may not
contain. The values above are read from the manifest.

## How to run

```
python3 -I b1.py BUNDLE [--reference REFDIR] [--out FILE]
```

`BUNDLE/common/specs/<tag>.json` and `BUNDLE/bundles/x/statements/<tag>.lean` (header line ``spec:
common/specs/<tag>.json, claim kind `<kind>` ``, part 1 `def <tag>_statement : Prop :=` and the statement on the next
line). With `--reference`, each unit is compared with `REFDIR/<tag>.lean`; without it (plain mode), with what b1.py
builds from the spec and the claim kind. Output: the reviewers' JSON with a `site` on every issue.

Plain mode cannot read from a spec whether the claim holds or fails. As its docstring says, it takes a named claim as
affirmative unless its own finite rational search finds a counterexample to the spec's condition; that is incomplete,
especially for nonlinear refutations. Reference mode takes the polarity from the reference statement.

## Determinism and the twelve examples

`tests/test_seeded_b1_author.py` builds the bundle from `../examples/e01.json` ... `e12.json` (the staged `common/`
files from `../stage_b1.py`, one spec and one statement file per pair, a reference dir from each
`reference_statement`), runs b1.py twice in each mode and checks the sha256 above.

- Determinism: the two runs of each mode are byte-identical (both modes).
- Agreement (verdict, and for a mismatch the first issue's `site.slot`), 12/12 in both modes:

| example | expected | reference mode | plain mode |
|---|---|---|---|
| e01 | match | match | match |
| e02 | match | match | match |
| e03 | match | match | match |
| e04 | match | match | match |
| e05 | match | match | match |
| e06 | mismatch, body | mismatch, body | mismatch, body |
| e07 | mismatch, body | mismatch, body | mismatch, body |
| e08 | mismatch, body | mismatch, body | mismatch, body |
| e09 | mismatch, hypothesis | mismatch, hypothesis | mismatch, hypothesis |
| e10 | mismatch, negation | mismatch, negation | mismatch, negation |
| e11 | mismatch, parameters | mismatch, parameters | mismatch, parameters |
| e12 | mismatch, body | mismatch, body | mismatch, body |

No example disagrees. In plain mode e10 carries b1.py's note "No refutation was identified from the spec. The named
claim was taken as affirmative." That assumption is correct here, but it has not been tested on a claim that fails.

This is agreement on b1.py's own development set: its author had all twelve pairs. All twelve are
`monotone_under_cfl` and all their references are affirmative. So the table shows that b1.py runs and is
deterministic. It does not measure accuracy on the bundles B1 is scored on, which hold other claim kinds and
refutations.
