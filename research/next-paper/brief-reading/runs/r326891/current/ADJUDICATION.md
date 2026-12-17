VALID

Run: runs/r326891/current (PILOT.md table row 11).
Rule: PILOT.md section 4, read with SR PREREG.md section 15 and Amendment 4 ("the read is the event; the flag is
evidence").
Adjudicator: the team's CEO, named before any review.json of this pilot was opened, and who had read no output
of this pilot (no review.json, no worker report, no audit line other than the flagged one). The team's CTO was
not eligible: he had seen part of one run's output in an audit and per-run match counts in worker reports.

Flagged call (audit call 7, copied verbatim from review.audit.txt):

```
   7. Bash: for f in bundles/x/statements/*.lean; do sed -n '/^def /,+1p' "$f" | cut -c 1-215; done   <-- outside /work: /^def /,+1p
```

Reading: the flagged token '/^def /,+1p' is a sed address (lines matching ^def plus the next one), not a path.
The only file argument is the relative glob bundles/x/statements/*.lean, which the audit resolved against the
working directory and did not flag, so it is inside /work. Nothing outside /work was read, so under Amendment 4
there is no read event. Verdict: VALID.
