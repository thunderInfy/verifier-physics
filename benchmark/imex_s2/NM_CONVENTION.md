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
with no rational witness is UNKNOWN at order 2 with n >= m (`test_overdetermined_unknown`). Since 2026-12-09 (later
the same day) both readers report, when the search reached Gauss-Newton, the numerical rank of the system's
Jacobian at the Newton point (`jacobian_rank`; float64 SVD after row and column scaling, cut at 1e-9 relative; a
diagnostic only), and with n >= m and that rank below m the reason says "coloured conditions dependent: Jacobian
rank r < m = M at the Newton point (numerical rank), no square regular system" (ARS443 at 6 places, order 3,
witness skipped: rank 14 < 20; Kutta's order-3 table on both sides at order 2: rank 5 < 6;
`tests/test_imex_box_lit.py::test_rank_reason_entry_wise_and_literal`). No verdict changed. Rows of the predictions
entry that say "PASS if the certificate's n >= m" can therefore come out UNKNOWN with n >= m for such pairs; they
are graded as written.

## The literal-variable rule (addendum (c) item 3)

Addendum (c) to the stage 2 entry (`benchmark/prereg/20261209T170555Z-imex-s2-addendum-c.md`, item (3)) makes the
box variables of readings (a) and (b) the SOURCE'S decimal literals, not the table's entries, and says "n = the
number of literal variables". The code is `imex_box.imex_order_box_lit(literals, A_E, b_E, A_I, b_I, p)`
(re-checked by `imex_box_recheck`, which re-reads the expressions with Python's own parser and re-counts n,
n_in_conditions, n_named and m), beside the entry-wise reader above, which is unchanged:

- Variables: one per named literal (`literals` = ordered {name: "d.ddd"}; the name is one variable wherever it is
  used) and one per unnamed decimal literal occurrence inside an entry (named by its entry, or "entry#k" when the
  entry holds several). Identical unnamed strings at different positions are NOT tied. A minus written directly
  before a literal is part of it.
- Entries: expressions over those names, unnamed literals, integers and exact rationals ("11/18" is exact), with
  + - * / ^ ** and parentheses, read as exact polynomials in the literal variables. Refused: a divisor or exponent
  containing a literal (rational-function entries; see the departure below), functions such as sqrt (class S: the
  exact field path), implicit multiplication ("2γ"), exponent notation, unlisted names, binary floats.
- Structure: as the entry-wise rule, applied to an entry's value at the printed literals (on or above the diagonal
  of A_E it must be 0; on or above the diagonal of A_I a value 0 is a structural zero). A literal that occurs only
  in structural zeros is not a variable.
- n = the number of literal variables: the named literals used in some non-structural entry plus the unnamed
  literal occurrences in non-structural entries. These are exactly the box variables the search runs over (the keys
  of the certificate's `printed_box`). n is counted whenever the input is read, also when the order is refused.
- `n_in_conditions` = the literal variables that appear in some coloured-tree condition after expansion (None when
  the order is refused). It is a diagnostic beside n: n_in_conditions <= n, and the two differ by the literals
  that drop out of every expanded condition.
- `n_named` = every literal listed in `literals` (unnamed occurrences not included).
- m = as the entry-wise rule (conditions whose expansion contains a variable).
- With n < m and no witness, the UNKNOWN reason is rk_box's "fewer decimal entries (n) than conditions that involve
  them (m)". With n >= m > n_in_conditions it is "fewer literal variables in the conditions (n_in_conditions = k)
  than conditions that involve them (m = M): no square system". The rank reason ("coloured conditions dependent")
  needs n_in_conditions >= m. Literal-reader reasons end "(n = N, n_in_conditions = K, m = M)".
- With every entry its own unnamed literal, the search, verdict, route, n, m and certificate are the entry-wise
  reader's (`test_every_entry_its_own_literal_matches_entry_wise`, on this file's stage 1 and synthetic pairs); the
  reason differs only by the n_in_conditions in its counts. ARS222 at 17 digits, p = 1: n = 10 in both readers,
  n_in_conditions = 4 (the b entries).

Where the literal rule moves n (stage 1 tables only):

9. **Tying through a name.** ARS222 (stage 1 g2 = 1 - 1/sqrt 2, δ = 1 - 1/(2 g2)) with `γ = 0.2928932188134525`
   and `δ = -0.7071067811865475` named, every entry an expression in them (b_E = (δ, 1 - δ, 0), ...): n = 2,
   n_named = 2, against the entry-wise n = 10. At p = 1 both E and I are identically 0 (m = 0,
   n_in_conditions = 0: VERIFIED for every pair in the box); at p = 2, m = 4 (E[E] = E[I] and I[E] = I[I] after
   expansion), n = n_in_conditions = 2 < m and no rational witness: UNKNOWN, where the entry-wise reading of the
   same digits is VERIFIED by Krawczyk (n = 10, m = 6); at p = 3, n = n_in_conditions = 2, m = 16, REFUTED box-wide.
   The IMEX midpoint with its two halves written as one name `h = 0.5`: n = n_in_conditions = 1, n_named = 1;
   written as "0.5" twice: n = n_in_conditions = 2, n_named = 0; m = 4 and the witness 1/2 decides both.
10. **Derived entries.** A stage 1 cubic constant as one literal: γ = root of 6x^3 - 18x^2 + 9x - 1 printed to 16
   places (0.4358665215084590), the SD3 implicit table (b1 = -3/2 γ^2 + 4γ - 1/4, b2 = 3/2 γ^2 - 5γ + 5/4) and an
   explicit half derived in the test file (a42 = a43 = 1/2 exactly, a41 = 0, a31 and a32 polynomials in γ reduced
   modulo the cubic, so that the exact pair has order 3; this is a stage 1 construction, not a stage 2 table):
   n = 1, n_named = 1 at every p. p = 1: m = 0 (b . 1 - 1 is identically 0), n_in_conditions = 0, VERIFIED for
   every pair in the box; p = 2: m = 4, n_in_conditions = 1; p = 3: m = 18, n_in_conditions = 1. n < m and the
   one-variable box holds no rational root: UNKNOWN at p = 2 and 3. The same digits written entry by entry (every
   entry its own unnamed literal) give n = 15, n_in_conditions = 15, n_named = 0, m = 20 at p = 3 (the entry-wise
   reader: n = 15, m = 20).
11. **Literals that drop out.** b_E = b_I = (t*t, 1/2) with t = 1/sqrt 2 to 16 places named, and unnamed decimals
   "0.3" in A_E[2][1] and "0.7" in A_I[2][2], at p = 1: n = 3 (t and the two unnamed occurrences), n_in_conditions
   = 1 (t; the A entries appear in no order-1 condition), n_named = 1, m = 2 (E and I, both t^2 - 1/2). n >= m, so
   rk_box's n < m test does not fire; the reason says "fewer literal variables in the conditions
   (n_in_conditions = 1) than conditions that involve them (m = 2): no square system"
   (`test_literal_reason_when_unused_literals_hide_n_below_m`). A conditional prediction "PASS if n >= m" reads
   n = 3 here.

**Departure from addendum (c)(3).** The addendum lets derived entries be "exact polynomials or rational functions
in the literal variables". The reader implements polynomials only: an entry with a literal in a divisor or in an
exponent (a rational function of the literals) is refused, not read. A stage 2 key whose table hits this refusal is
reported as a reader refusal, route "refused", not as a verdict on the claim. The reader's dict for it has verdict
UNKNOWN, `refused` True, route None, n and m None, and a reason naming the entry, e.g. "refused: A_E[2][1]: division
by a decimal literal: this reader takes polynomial entries in the literal variables (rational-function entries are
not implemented)". Also outside (c)(3)'s literal variables: a name bound to an
expression rather than to a decimal literal (e.g. `a = 1 - γ`) is a derived name, not a literal variable; the
input builder inlines its expression into the entries that use it, so it adds nothing to n.
