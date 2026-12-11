# Reader v4 STEP 2 check after A5 (NamedTuple parser fix)

Bar (plan entry 20261211T022333Z, STEP 2; entry 20261211T030746Z): false VERIFIED = false REFUTED = 0 with the v4 reader (benchmark/ec_s4/v4/reader) on every existing toy and mutation set and on the A5 toys; every verdict that differs from the frozen reader (tree 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad) is listed.

| set | cases | false VERIFIED | false REFUTED | crash | verdict or reason changed vs frozen |
|---|---|---|---|---|---|
| A5 toys (new) | 23 | 0 | 0 | 0 | 23 |
| A3' toys | 37 | 0 | 0 | 0 | 0 |
| frozen reader's own tests (test_ec_s4_reader.py, test_ec_s4_reader_adversarial.py, test_ec_s4_reader_r2.py, test_ec_s4_reader_refreeze.py) | 272 passed in 19.87s | - | - | - | 0 failing |
| C3 round (counted; reader alone) | 189 | 0; 0 | 0; 0 | 0 | 0 |
| mutation round 2, batch A | 3326 | 0 | 0 | 0 | 0 |
| mutation round 2, batch B | 1975 | 0 | 0 | 0 | 0 |
| mutation round 2, batch C | 1703 | 0 | 0 | 0 | 0 |

A5 toys: the expected verdict is the truth here (entry 20261211T030746Z); for the A3' toys, the expectations of make_toys.py (truth by construction). C3: truth from CASES.json; round 2: r2_truth labels (exact evaluation), outcomes by r2_run.classify.

## Verdicts changed versus the frozen reader on existing toys and cases

None: on every existing toy, test and case, the v4 reader gives the frozen reader's verdict and reason.

