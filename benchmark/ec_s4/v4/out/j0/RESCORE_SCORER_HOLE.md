# Scorer hole rescored (correction 20261212T083000Z)

run_toys_f5.false_verdict returned None (not scored) for the Julia labels 'driver failed' and 'timeout', and run_toys_ix.false_verdict for any label it did not know, so a toy whose Julia driver died or timed out would have been silently left out of the false-verdict counts (a harness fault, not a reader fault). Both now count 'driver failed' / 'timeout' as a throw and raise on any other unknown label, as run_toys_blind1.false_verdict does. Every committed record they scored, rescored from the record alone:

| record (sha256) | rows | Julia labels | false flags as stored (all readers of the record) | false flags rescored | flags changed |
|---|---|---|---|---|---|
| `out/f5/main/toys_f5.json` (1f7b2c9a84732da9) | 53 | EC 16, error 15, not EC 22 | 53 | 53 | 0 |
| `out/a7/main/toys_a7_main.json` (065aae449c864198) | 35 | EC 20, error 11, not EC 4 | 38 | 38 | 0 |
| `out/a7/toys_a7.json` (540794aab15c3794) | 35 | EC 20, error 11, not EC 4 | 14 | 14 | 0 |
| `out/a7/f5/toys_f5_a7.json` (91b1665ba9236cf4) | 53 | EC 16, error 15, not EC 22 | 19 | 19 | 0 |
| `out/ix/toys_ix_main.json` (82d153578f041f1c) | 40 | (julia_ix.json) | 30 | 30 | 0 |
| `out/ix/toys_ix.json` (cd25e172e1ca496f) | 74 | (julia_ix.json) | 0 | 0 | 0 |

Flags changed in all: 0. No record holds a 'driver failed' or 'timeout' label (nor any label the rule does not know), so no count moves: every false-verdict count printed from these records (TOYS_F5.md, TOYS_A7*.md, TOYS_F5_A7.md, TOYS_IX*.md, the inventory's fault-12 / fault-10 rows, the papers' fault numbers) is unchanged.

