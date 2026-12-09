# n and m: the IMEX box reader's rule beside the predictions entry's convention

Written 2026-12-09, when the reader `physverify/imex_box.py` (reading (a) of
`benchmark/prereg/20261209T105719Z-imex-stage2.md` (d)) was built, BEFORE any stage 2 reading. Every example below is
a stage 1 table (or a pair built from one) run through the reader; no stage 2 table was read or run. The code was not
tuned to the entry: where the two rules differ, the affected prediction rows are misses, as the entry's (c) says.

## The two rules

**The predictions entry** (`benchmark/prereg/20261209T141930Z-prereg-imex-s2-predictions.md`, (c)): n = decimal box
entries of the pair (A_E, b_E, A_I, b_I); an entry printed as an integer, 0 included, is exact. m = coloured-tree
conditions of order <= p (2, 4 and 14 trees at orders 1, 2, 3) that involve a box entry. n < m with no rational
witness gives UNKNOWN (no square system).

**The code** (`imex_box.ImexProblem`, re-counted independently by `imex_box_recheck.counts`):

- n = the number of box variables: every entry of A_E, b_E, A_I, b_I printed as a decimal literal (d.ddd), except
  the structural zeros. Structural zeros: every entry on or above the diagonal of A_E (it must read as 0, or the
  pair is refused), and every entry on or above the diagonal of A_I that reads as 0, whether printed "0" or "0.000".
  Integers and fractions ("a/b") are exact and are not variables. Each printed entry is its own variable, even when
  two entries print the same digits.
- m = the number of coloured trees of order <= p (cumulative: 2, 6, 20 at p = 1, 2, 3) whose residual, EXPANDED as a
  polynomial in the box variables, still contains a variable. A condition that holds identically, involves only
  exact entries, or whose box variables cancel in the expansion is a number: it is checked exactly (0 passes; a
  nonzero one is a box-wide REFUTED) and is not counted.
- Both are top-level integers of every certificate (`n`, `m`) and of the returned dict; `m` is None only when the
  order was refused (p outside 1..3), and both are None when the input was refused before counting (a binary float,
  bad shapes, A_E not strictly lower triangular).

## Where they can differ

1. **Conditions that hold identically or involve only exact entries.** Same rule in words ("involve a box entry"),
   but the code decides it on the expanded polynomial, and a count made from the table's structure can miss
   zeros. Examples:
   - ARS222 at 17 significant digits, p = 3: m = 18, not 20. E[E[E]] = sum b_E,i a_E,ij c_E,j and E[E[I]] reduce
     to the constant -1/6: b_E[3] = 0 exactly and c_E[1] = c_I[1] = 0 (both first rows of A are structural zeros).
     They are not counted (and they are what makes order 3 fail, box-wide).
   - IMEX midpoint (A_E = [[0, 0], [1/2, 0]], b_E = (0, 1); A_I = [[0, 0], [0, 1/2]], b_I = (0, 1)), with the halves
     printed "0.5": n = 2, m = 4. Trees E and I are b . 1 - 1 with b exact: numbers, not counted.
2. **Cancellation inside a condition.** A row of A_I with exact entries 1 and -1 gives c_I[2] = 0 exactly, so b_I[2]
   (a decimal) drops out of I[I] = b_I . c_I after expansion: I[I] is not counted, though its tree "mentions" a
   decimal entry. Pair A_E = [[0, 0], [1, 0]], b_E = (1/2, 1/2), A_I = [[0, 0], [1, -1]], b_I = ("0.5", "0.5"),
   p = 2: n = 2, m = 2 (I and I[E]); E[I] is the constant -1/2, a box-wide REFUTED.
3. **c rows.** The code reads the autonomous form, as `irk_imex.imex_order`'s default (check_c=False): no c vector is
   an input, no row-sum condition (c = A 1, or c_E = c_I) is added, so a printed c is neither in n nor in m. The
   entry counts coloured-tree conditions only, so this agrees with it; it differs from a reader that would take a
   printed c as entries plus s conditions each (rk_box's Butcher form with c does that for one table).
4. **Structural zeros printed as decimals.** "0.0" on or above the diagonal (of A_E always, of A_I when it reads 0)
   is an exact structural zero in the code, not a variable. The entry's wording ("an entry printed as an integer,
   0 included, is exact") would count it as a decimal box entry. Example: the IMEX midpoint with every zero
   printed "0.0" and the ones "1.0": the code has n = 7 (A_E[2][1], b_E[1], b_E[2], A_I[2][1] below the diagonal,
   A_I[2][2], b_I[1], b_I[2]); the entry's rule gives 12 (the 5 zeros on or above the diagonals added); m = 6 by
   both. A printed "0.0" BELOW the diagonal, or in b, is a box variable in both rules.
5. **Exact rationals in a decimal table.** Text "a/b" (an int, a Fraction) is exact in the code, so it is in
   neither n nor m's variables. The entry names integers as exact and counts "decimal" entries, so a fraction is
   outside its n as well; the two differ only through what an adapter hands over: a literal that the source writes
   as an expression (1/3, a root) and that the adapter evaluates to a decimal string is a box variable.
6. **Conditions involving only one of E or I.** Every coloured tree counts, rooted at either colour, coupling or
   not, if its expansion has a variable. With one side exact, that side's own trees are numbers. ARS443 with A_E,
   b_E written exactly and A_I, b_I printed to 6 places: n = 14, m = 4 at p = 2 (E and E[E] not counted) and m = 16
   at p = 3 (E, E[E], E[E,E], E[E[E]] not counted); with both sides printed, n = 28, m = 6 and 20.
7. **The same constant printed several times.** gamma at three places of A_I and b_I is three variables in the code
   (ARS222: n = 10 although the table has two irrational constants, gamma and delta). The entry counts entries, not
   constants, so it agrees; a count of distinct constants would not.
8. **Cumulative m.** Both rules count trees of order <= p: m <= 2, 6, 20 at p = 1, 2, 3 (the entry's rows say
   "m = 6" at order 2).

## Not a counting difference, but it moves the (c) rows

n >= m is necessary for route (a2), not sufficient: (a2) needs a square REGULAR system at the exact pair, and the
coloured conditions can be dependent there. With c_E = c_I the order-3 coupling conditions are: ARS443's exact
Jacobian of its 20 conditions has rank 14 (`tests/test_imex_box.py::test_ars443_krawczyk_when_witness_skipped`), so
without its rational witness ARS443 would be UNKNOWN at order 3 although n = 28 >= m = 20. With b_E = b_I and
c_E = c_I, order 2 already is: E[E] - E[I] - I[E] + I[I] is stationary at every such pair, and a pair of that kind
with no rational witness is UNKNOWN at order 2 with n >= m (`test_overdetermined_unknown`). The reader reports the
Krawczyk failure as the reason; it does not compute the rank. Rows of the predictions entry that say "PASS if the
certificate's n >= m" can therefore come out UNKNOWN with n >= m for such pairs; they are graded as written.
