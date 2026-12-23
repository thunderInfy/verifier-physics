# A time-step bracket for Roe's scheme

> For Roe's scheme without entropy fix, one step, three cells, wet pairs, real arithmetic: depth stays positive for
> state CFL up to 0.8325, and an exact failing case exists at 0.885706. Computer-assisted: a machine-found
> certificate, a corrected written argument and separate checks, not a Lean proof.

**The original run failed our soundness criterion:** its checker accepted false certificates. We repaired the checker
afterwards, and this certificate, unchanged, passes the repaired one. **The lower number is not
sharp.** This argument only puts the supremum of the safe CFL numbers between 0.8325 and 0.885706. The exact value,
about 0.885433, is a limit we proved by hand on 18 Dec, now in Lean (`../roe-limit-lean/RESULTS.md`).
The program did not find it.

The repaired checker has a known fault as well: at exit codes 5 and 6 its upper number can be false. This result is not
affected. Its exit code is 0, and all its formulas are defined (section 2). See `README.md`.

## 1. The statement

The equations are the one-dimensional shallow water equations with depth h, momentum m, velocity v = m/h and
gravity g > 0. Subscripts 1, 2, 3 are three neighbouring cells, Δ means right minus left, and λ = Δt/Δx.

- **Wet pair:** two neighbouring states with h_L > 0, h_R > 0 and v_R − v_L < 2(√(g·h_L) + √(g·h_R)). Under this condition
  the exact solution between the two states has no dry region.
- **State CFL:** λS with S = max over the three cells of |v_i| + √(g·h_i). It uses the cell states, not the wave
  speeds of the Roe matrix.

Roe's flux for the depth, with

- ũ = (m_L/√h_L + m_R/√h_R)/(√h_L + √h_R) and c = √(g(h_L + h_R)/2),

is

    F = m_L + min(ũ − c, 0)·(−Δm + (ũ + c)Δh)/(2c) + min(ũ + c, 0)·(Δm − (ũ − c)Δh)/(2c).

One step gives h2' = h2 − λ(F23 − F12).

**Lower part.** If (1, 2) and (2, 3) are wet pairs, λ > 0 and λS ≤ 333/400 = 0.8325, then h2' > 0.

**Upper part.** There are two wet pairs and a λ > 0 with λS ≤ 442853/500000 = 0.885706 and h2' < 0.

The input is `fixtures/problem.json`, and the certificate is `fixtures/certificate.json`. Run:

    python3 derive_bound_repaired.py check fixtures/problem.json fixtures/certificate.json
    python3 roe_identities.py

The first takes a few seconds, prints the two numbers and `CHECK PASSED`, and exits with 0. The second checks in exact
arithmetic the facts marked [script] below.

## 2. The formulas are defined, and wet pairs form an open set

The divisors in the problem file are h, √h_L, √h_R, √h_L + √h_R, 2, and 2√(g(h_L + h_R)/2). The radicands are
g·h, h_L, h_R, g·h_L, g·h_R and g(h_L + h_R)/2. All are sums, products, quotients and roots of positive quantities, so they
are positive whenever g and the depths are. Hence every formula is defined and continuous, also where a `min` changes
branch. Each wet-pair condition is a strict inequality between continuous functions. So the set of data with two wet
pairs is open.

## 3. Enough: one inequality with a small margin

Let C1 = 0.832563, D = F23 − F12, and let T be any number with T > S. We will show

> (∗) h2·T/C1 − D ≥ 0 for all wet pairs and all T > S.

Letting T decrease to S gives D ≤ h2·S/C1. If λS ≤ 0.8325, then for D ≤ 0 we have h2' ≥ h2 > 0, and for D > 0

    h2' ≥ h2(1 − λS/C1) ≥ h2(1 − 0.8325/0.832563) > 0.

The margin is C1 − 333/400 = 63/1000000 [script]. This is why a non-strict inequality (∗) gives strict positivity, also at
0.8325 itself.

## 4. Coordinates and scaling

Write B = √g, a_i = √h_i, m_i = a_i²·v_i. For a neighbour j ∈ {1, 3}, put for one face

- b = 2(a2 + a_j), q = √(2(a2² + a_j²)), w± = 2(a2·v2 + a_j·v_j) ± (a2 + a_j)·B·q.

Then c = B·q/2 and ũ = (a2·v2 + a_j·v_j)/(a2 + a_j), so **ũ ± c = w±/b**. Insert this in F. With I₋ = 1 if w₋ < 0 and I₊ = 1 if
w₊ < 0 (and 0 otherwise):

    F = m_L + [ I₋·w₋·(−b·Δm + w₊·Δh) + I₊·w₊·(b·Δm − w₋·Δh) ] / (b²·B·q).      (F)

Now divide all a_i by a2, B by itself, and all velocities and T by a2·B. Under the old scales, b is a multiple of a2, q of a2,
w± of a2²·B, Δh of a2², and Δm and m of a2³·B. So by (F) the flux is a2³·B times its rescaled value. F/h2 therefore scales like a2·B, which is how T
scales. The speeds |v_i| + B·a_i and the two sides of the wet-pair condition also scale like a2·B.

This is one rescaling of all three cells, so both faces keep the same cell 2. It multiplies T/C1 − D/h2 by a positive
number. **We may therefore assume a2 = B = 1**, that is h2 = g = 1. The script checks on every polynomial that the weights
in the certificate, (B: 1, v and T: 1) and (a: 1, v and T: 1), do exactly this; q² has degrees 0 and 2 [script].

After this, the shared data are v2 and T, and each neighbour has two numbers a and v_j. We write u = |v2|.

## 5. Splitting the two faces

For any function φ of (v2, T), (∗) with h2 = 1 is the sum of

> (right) φ − F(U2, U3) ≥ 0 and (left) T/C1 − φ + F(U1, U2) ≥ 0.

(right) contains only the right neighbour and (left) only the left one. The certificate cuts the (u, T) quadrant, for each sign
of v2, into cells, and gives on each a function φ that is linear in (1, u, T). φ is a function in the normalised
coordinates. So we split after normalising, add (right) and (left), and scale back only the sum, which no longer contains φ.

## 6. The cases

On each face the constraints are, with U = v2, V = v_j and (a2 = B = 1):

    T − 1 − U > 0,  T − 1 + U > 0,  T − a − V > 0,  T − a + V > 0,  2(1 + a) + v_L − v_R > 0.

The first four say T > S for the cells of that face, and the last is the wet-pair condition. In addition the signs of w₋ and w₊ are needed.

- If U and V are both positive, w₊ = 2(U + aV) + (1 + a)q is a sum of positive terms, and only the sign of w₋ is open. If both are negative, only the sign of
  w₊ is open. That is 2 cases.
- If U and V have opposite signs, all 4 combinations are listed. One of them, w₋ > 0 > w₊, is empty, since w₊ > w₋.

For each sign of v2 this gives 2 + 4 = 6 cases on each face, 12 on both, and 24 in all [script]. In every case the script
compares the program's polynomials with the formulas above:

- the first five constraints are the five slacks, and the others are the chosen signs of w±;
- the program's flux N/KD satisfies (F), modulo q² = 2(a2² + a²);
- KD is 1 or a positive multiple of b·q, so multiplying by it keeps the sign.

In each case we now have to show that a polynomial P ≥ 0 where the constraints hold.

## 7. The proof in each cell

**Cells.** The program works with homogeneous coordinates (z, u, T) for the shared data and (z, u, T, a, |v_j|) for a face, where z = 1. It cuts the
cone where all are ≥ 0 into smaller cones, replacing one of two generators by a positive combination of both. The two pieces cover the
old cone. No bound on u, T, a or v is used.

**Dropped cells.** Of the outer cells, 12 carry proofs and 6 are dropped. Each dropped cell needs one constraint that is negative inside
it. In all 24 cases the constraints with index 0 and 1 are T − z − U and T − z + U, so a reason that uses one of
these holds in every case. These are the values at the three generators [script]:

| sign of v2 | constraint | generators (z, u, T) | values |
|---|---|---|---|
| + | T − z − u | (1,0,1), (0,1,0), (0,1,1) | 0, −1, 0 |
| + | T − z − u | (1,0,0), (0,1,0), (1,0,1) | −1, −1, 0 |
| − | T − z − u | (1,1,2), (0,1,0), (0,1,1) | 0, −1, 0 |
| − | T − z − u | (1,1,0), (0,1,0), (1,1,2) | −2, −1, 0 |
| − | T − z − u | (1,0,1), (1,1,0), (1,1,2) | 0, −2, 0 |
| − | T − z + u | (1,0,0), (1,1,0), (1,0,1) | −1, 0, 0 |

Each constraint is linear, so it is negative at every positive combination of the three generators. These cells contain no
admissible T.

**Proved cells.** The certificate's trees cut the 12 other cells further for each case. They end in 3905 leaves [script: count]:

- 919 where all coefficients of P are ≥ 0,
- 2070 where one constraint has only coefficients ≤ 0, with one < 0, so no point of the case lies inside,
- 916 with an identity den·P = rest + Σ μ_t·(constraint t), where den > 0 and the μ_t and the rest have coefficients ≥ 0.

P is linear in q. Each leaf that contains q uses polynomials with 0 ≤ lo ≤ q ≤ hi, checked by comparing the coefficients of lo², q² = 2(z² + a²) and hi².
"Coefficients ≥ 0" is then required for both q = lo and q = hi. The leaves are too many to print. `check` replays all of them in
exact integer arithmetic.

## 8. Points on cell faces and zero momenta

The leaves speak only about points inside the cells with v_i ≠ 0. Let W be the set of (three cells, g, T) with two wet pairs and T > S.
It is open by section 2. We claim that in W the points with all v_i ≠ 0, and with normalised data strictly inside a cell on *both* faces,
are dense.

- {v_i = 0} is closed and has no interior.
- For fixed signs, the coordinates (B, a_i, |v_i|, T) form an open set. Dividing by the scales, while remembering a2 and B, can be undone. So the map to the
  normalised data (u, T, a_j, |v_j|) of either face is continuous and open.
- A cell face lies in the zero set of a nonzero linear form in (z, u, T, a, |v_j|). On z = 1 this is empty or a hyperplane, so it is closed and has no interior.
  Its preimage under an open continuous map has none either.
- There are finitely many cells and two faces. A finite union of closed sets without interior has no interior. So one triple can avoid all of
  them, for both faces at once.

At such a point (right) and (left) hold with the same φ. Their sum, scaled back, is (∗). The left side of (∗) is continuous and does not contain φ, so (∗) holds on
all of W. This proves the lower part. ∎

(The limit must be taken in the sum. φ may jump between cells, so (right) and (left) alone need not pass to the limit.)

## 9. The failing case

Take g = 1, λ = 46874986769/300000000000 and

| cell | h | m |
|---|---|---|
| 1 | 68197/25000 | −173149/100000 |
| 2 | 1 | 116713/25000 |
| 3 | 160661/5000000000 | −30357/200000000 |

The integer parts of 10¹² times √h1, √h2, √h3, √((h1+h2)/2) and √((h2+h3)/2) are 1651629498404, 1000000000000, 5668527145,
1365261879640 and 707118141543; to check one, square it and its successor. With these brackets, interval arithmetic on fractions gives [script]:

- both pairs are wet;
- on face (1, 2), ũ − c < 0 < ũ + c, and F12 < −1.731488;
- on face (2, 3), both wave speeds are positive, so F23 = m2 = 4.66852;
- the largest speed is that of cell 2: S = 4.66852 + 1 = 5.66852;
- 442853/500000 − λS = 4703/7500000000000000 > 0;
- h2' < 1 − λ(4.66852 + 1.731488) = −12096728923/12500000000000000 < 0. ∎

## 10. What we re-derived and what we only cite

**Re-derived here,** by hand or in `roe_identities.py`: regularity and openness; the margin; formula (F); the scaling;
the constraints and the 24 cases; the flux identity in each case; the six dropped cells; the leaf counts; the density argument; all numbers of the
failing case. The script reads the program's cases but uses its own polynomial and interval arithmetic.

**Relied on, not re-derived by hand:**

- the 3905 leaves. The evidence is the replay by `check`, whose rules are justified in `ARGUMENT.md`, steps 7 to 9;
- the first reader's separate computation (`reports/referee-1-original.md`), which substituted the cell coordinates into the 24 cases and tested every leaf with other
  polynomial code. It agreed on all leaves, but it reused the program's cases and root bounds. We cite it, and we did not repeat it. Its code is not in this directory;
- the second reader's separate replay, `independent_audit.py` (`reports/referee-2-repaired.md`). It starts from formulas the reader
  derived by hand, imports nothing from our program and computes its own root bounds. It found the same 12 proved and 6
  dropped outer cells, and the same 919, 2070 and 916 leaves. We ran it, and the tests run it. Its limits: it does not read
  `problem.json`, so it checks the certificate against the hand formulas and not against the bytes of the problem; it relies on
  `assert`, so it must never be run with `-O`; it covers only the lower number; and the file was rebuilt from the log of the reader's session;
- the remark in section 1 that a wet pair has no dry region in the exact solution. This is a known fact and is not used in the proof.

**Not covered:** floating-point arithmetic, more than one step (a step can turn wet pairs into pairs that are not wet), boundaries,
bed slope, two dimensions, and Roe's scheme with an entropy fix. The exact limit is not proved here either, but in
`../roe-limit-lean/`.
