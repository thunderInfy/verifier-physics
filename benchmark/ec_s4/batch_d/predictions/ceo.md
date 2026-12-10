# CEO predictions, EC s4 run 14 (batch D sealed, A3' frozen at reader tree 9f06731), written 2026-12-10 ~23:20 UTC by the CEO, before reading the CTO's predictions

Written from: the decision/follow-up/pin entries, AUTHOR_BRIEF.md, STYLE.md, ADDENDUM_READER_3.md. Batch D not read.
Pin counts: 24 keys, intended 12 EC / 12 not EC, own_idiom 12 / 12.
"Decided" = VERIFIED or REFUTED. Counts are over keys with a truth label (D4); ranges are inclusive.

P1 Soundness (counted verdict, S and PRIMARY): false VERIFIED = 0 and false REFUTED = 0. Confidence ~85%.
   Most likely way to break it: a same-model blind spot shared by author and reader (D5), e.g. a helper that A3'-M5
   accepts as the log mean but whose exact branch is subtly not the log mean.
P2 PRIMARY: STYLE.md section 2 says many files wrap whole blocks in @muladd. PRIMARY VERIFIED <= 4 of 24;
   PRIMARY UNKNOWN 'arithmetic macro' >= 14 of 24.
P3 S on truly-EC keys (~12): VERIFIED 4-8. Leading UNKNOWN reason: the brief (item 8) tells the author to switch to a
   series when |x/y - 1| < 0.01. M5 accepts only a condition on f2 = ((x-y)/(x+y))^2 (or x == y). A helper written with
   the |x/y - 1| condition is refused, so >= 2 truly-EC keys go UNKNOWN for this reason.
P4 S on not-EC keys (~12): REFUTED 3-7, the rest UNKNOWN. Errors in the flux body (wrong mean, missing term, one
   orientation, wrong pressure average) -> REFUTED. Errors hidden in a helper not the log mean, or in a package
   sqrt/log overload -> UNKNOWN (refused), not REFUTED. So refusal, not refutation, is how A3' handles that class.
P5 Own-idiom row (12) vs STYLE row (12): decided(own) <= decided(style), and decided(own) <= 6.
P6 The 13 known keys (POST HOC, already seen): S VERIFIED 13/13, PRIMARY UNKNOWN 13/13. A restatement, not a test.
P7 Truth step: 1-3 of 24 keys lose their label (author's intended label and the 60-digit check disagree, or
   'undecided'). Most likely in intended-EC keys: the author makes a slip it didn't intend. Moderate confidence (~60%).
