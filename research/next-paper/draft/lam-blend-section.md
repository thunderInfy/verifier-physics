# Fluxes that contain the time step

The tool refused every flux that uses the ratio lam = dt/dx, Lax-Friedrichs among them. For one family of such fluxes
the limit can be found by hand for any smooth f, not only for Burgers' equation. We proved it and checked the proof in
Lean. **The tool had no part in this.** We wrote the scheme in Lean ourselves, so nothing here was read from a formula
string or from code.

The family blends two old schemes for u_t + f(u)_x = 0. Between the states a and b, put

    m = (a + b)/2 - (lam/2) (f(b) - f(a)),
    F(a, b) = w f(m) + (1 - w) [ (f(a) + f(b))/2 - (b - a)/(2 lam) ],

with a constant weight w between 0 and 1. The first part is Richtmyer's flux, the second is that of Lax-Friedrichs. So
w = 0 is Lax-Friedrichs, w = 1/2 is FORCE and w = 1 is Richtmyer. The new value of a cell b with neighbours a and c is

    H(a, b, c) = b - lam (F(b, c) - F(a, b)).

The scheme is *monotone* for states in an interval I if H never decreases when one of the three states is raised and
the other two are held fixed, all of them in I.

**Theorem (proven in Lean).** Let lam > 0, let f be continuously differentiable on the whole line, and let I = [lo,
hi] with lo < hi. The scheme is monotone for states in I if and only if one of these holds:

1. lam |f'(u)| <= 1 and w (1 + lam |f'(u)|) <= 1 for every u in I;
2. lam f'(u) = 1 for every u in I;
3. lam f'(u) = -1 for every u in I.

In cases 2 and 3 the scheme copies the left or the right neighbour exactly, whatever w is.

**What it says for named schemes.** Lax-Friedrichs and FORCE have the same limit, lam |f'| <= 1. Up to w = 1/2 the
weight costs nothing. Above 1/2 the limit falls to (1 - w)/w and reaches 0 at w = 1: Richtmyer's scheme is monotone
only if f' = 0 on all of I, or if it is an exact shift. For Burgers' equation with |u| <= M no shift is possible, and
the limit is lam M <= 1 together with w (1 + lam M) <= 1.

Take the weight w = 1/(1 + c), where c is a Courant number that the user prescribes, 0 < c <= 1. Then the limit is lam
|f'| <= c, apart from the shifts. So such a scheme is monotone when c really bounds lam |f'| on I. If c is too small,
the scheme is not monotone, unless it is an exact shift. This covers a constant c only. GFORCE with a wave speed
computed from the two states has a weight that varies, and the theorem says nothing about it.

**Why it is true.** Put s = lam f'(u). At three equal states u the derivatives of the update are

    (1 + s)(1 - w + w s)/2,    w (1 - s^2),    (1 - s)(1 - w - w s)/2.

All three must be at least 0. That forces |s| <= 1, and w (1 + |s|) <= 1 unless |s| = 1. If |s| = 1 at one point while
w > 1/2, then |s| cannot pass through the values between (1 - w)/w and 1, so by continuity it is 1 on all of I. Nor
can s pass through 0, so it keeps one sign. That is one of the two shifts.

In the other direction, take any states in I. Since lam |f'| <= 1, m lies between its two states, so the limit also
holds there. Write p = lam f'(m(b, c)), q = lam f'(m(a, b)) and s = lam f'(b). The derivatives of H are

    H_a = (1 + lam f'(a)) (1 - w + w q)/2,
    H_b = w (1 - (1 + s) p/2 + (1 - s) q/2),
    H_c = (1 - lam f'(c)) (1 - w - w p)/2.

The first and third are at least 0 because w (1 + |q|) <= 1 and w (1 + |p|) <= 1. The second is at least w (1 - (1 +
s)/2 - (1 - s)/2) = 0, because p <= 1 and q >= -1.

**What was checked.** Lean accepts the proof with its three standard axioms. We run it by hand with a script; the
repository's automatic tests compare the recorded run with the files but do not run Lean on this proof. A language
model from another family, given the claim in English and the Lean files, wrote its own definitions first and found
that ours match. It also tried 79 settings in exact fractions. The 44 that should be monotone showed no decrease, and
in each of the other 35 the new value dropped when one state was raised and the other two were kept. That is a test of
the statement, not a second proof. The model had been told the claim, so it did not find the limit independently.

**What is known.** The general test for a monotone scheme is standard. A scheme with a locally Lipschitz two-point flux F
is monotone if and only if F does not decrease in its first state, does not increase in its second, and |F_a(v, w)| +
|F_b(u, v)| <= dx/dt for all u, v, w, where F_a and F_b are the derivatives of F in its first and second state. This is
Lemma 4.8 of the
[lecture notes by Mishra, Fjordholm and Abgrall](https://www.uio.no/studier/emner/matnat/math/MAT4301/h23/numcl_notes.pdf)
(page 50), where the proof is
left to the reader. Our theorem works out what that test means for this family. The threshold is known too. Slides 20
and 21 of a [lecture by Toro on FORCE-type schemes](http://www.prague-sum.com/download/2012/Toro_1-FORCE.pdf) give w <= 1/(1 + |c|) as the line between monotone and non-monotone
blends, with c the Courant number. The slides state no hypotheses on f and give no proof, and the properties listed
just before are those of linear advection. We have not found a source that states the exact condition for a general f.
That is one search, and we have not read Toro's book (2009, section 18.2.2) or Toro and Titarev's paper on GFORCE
(2006), so we do not claim that the theorem is new.

**Not covered.** Weights that depend on the states, systems, floating-point arithmetic, and any existing code.

## Where the numbers come from

- The fluxes with dt/dx that the tool refused: [the section on unseen fluxes](unseen-fluxes-section.md), set A.
- The theorem, the named schemes and the axioms: [`../lam-blend-lean/`](../lam-blend-lean/), with the statements and the
  recorded run in [RESULTS.md](../lam-blend-lean/RESULTS.md) and [check.json](../lam-blend-lean/check.json).
- The 79 settings (44 and 35): [the other model's report](../lam-blend-lean/referee/referee.json), written by
  gpt-6.3-astra at high effort.
