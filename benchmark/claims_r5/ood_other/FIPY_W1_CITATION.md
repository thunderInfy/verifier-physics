# usnistgov/fipy w1: why claim 0 cites lines 169-176 of a 151-line file

The slot: benchmark/claims_r5/out/usnistgov__fipy/w1/claims.json (sha256
de19eaa31eae2e7e17b7db9ca3f3269c8f6a36d97330c4eb9c90350369be489a), refused at load by the quote check (QUEUE.json
`refused_slots`): claim 0 doc_evidence[0] is `_docstrings/fipy/terms/transientTerm.py.md`, lines [169, 176], quote
"The `TransientTerm` represents", and the file has 151 lines. Its `tableau_source.text` gives the same range.

## Verdict

None of (a), (b) or (c). The quoted text is real and is in the cited file, at line 6. The line numbers are offset by
163 because the writer read the file through one `cat -n` command over several files. `cat -n` numbers lines
continuously across all its arguments, so the writer saw this file's lines 6-13 numbered 169-176. This is a
mis-citation caused by how the writer's own tool output numbered lines. Nothing was fabricated, and the input was not
shorter or different from what the checker reads. The refusal at load is still correct, because the range it
names does not exist in the file.

## Evidence

1. **The input copy is the file the checker reads.** The clean-room manifest
   benchmark/claims_r5/out/usnistgov__fipy/w1/claims.json.clean.json lists 114 input files staged from main into
   /work. For `_docstrings/fipy/terms/transientTerm.py.md` it records sha256
   fc05232fe2545528a573ffb2b67d4ac3b5a2663c63459edfaa2b95906bb909d8. That is the sha256 of
   benchmark/claims_r5/docs/usnistgov__fipy/_docstrings/fipy/terms/transientTerm.py.md as committed (151 lines). The
   writer's copy was neither shorter nor different, which rules out (b).
2. **The quote is in that file.** "The `TransientTerm` represents" is line 6. The formula follows on lines 8-11 and
   "where :math:`\rho` is the `coeff` value." is line 13. No other file in the fipy bundle contains the phrase. This
   rules out (c) and, for the text, (a).
3. **Where 169-176 came from.** The writer's session stream (session_log `w0774.jsonl`, named in the manifest above
   and kept outside this repository) has 7 tool calls. The second one is
   `cat -n _docstrings/fipy/steppers/*.md _docstrings/fipy/terms/transientTerm.py.md`, run in the bundle folder.
   The four stepper files have 126 + 17 + 11 + 9 = 163 lines (`__init__.py.md`, `pidStepper.py.md`,
   `pseudoRKQSStepper.py.md`, `stepper.py.md`). In that call's output the transientTerm header is numbered 164, and
   the stream shows `169\tThe `TransientTerm` represents` followed by the `.. math::` block. 169 - 163 = 6 and
   176 - 163 = 13, so the cited range is exactly the docstring's formula paragraph, file lines 6-13.
4. **The other writer read the same lines correctly.** The w2 slot's claim on `TransientTerm` (resolved claim
   usnistgov/fipy#0, see ood_other.json) cites lines 6-11 of the same file with the same quote.

tests/test_ood_other_r5.py checks items 1, 2 and the 163-line offset from the committed bundle files.

## What it implies (no change made here)

The w1 writer's claim was a real one (TransientTerm, method_class `other`, scheme and order null), and under the
w2 reading it is OUT OF DOMAIN `other` / `no_scheme_stated` anyway, so it would add no IN DOMAIN claim. For later
rounds, the writer brief could say that line numbers must come from a per-file view (`cat -n` on one file, or the
Read tool), not from a multi-file `cat -n`.
