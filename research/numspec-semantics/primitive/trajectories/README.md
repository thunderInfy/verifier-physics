# Finite-time agreement on the whole integer grid

At λ = 1, fix the reference flux `NumSpec.Primitive.Finite.F0` from
[Finite.lean](../finite/Finite.lean). It satisfies `Cost F0 1`. By
`F0_lower_iterate`, its iterates preserve exactly the global lower bounds
of every admissible primitive.

[Trajectories.lean](Trajectories.lean) proves
`NumSpec.Primitive.Trajectories.finite_trajectories`. Choose any ε > 0,
any natural horizon N, any finite set of extra flux queries in ℝ² (possibly
empty), and any finite set of initial primitives P : ℤ → ℝ. Each P must
satisfy `Admissible 1 P` and either `Summable (D P)` or finiteness of the
range of `D P`. The two kinds of data can be mixed. Summable slopes may have
infinite support, and finite-range slopes include periodic sequences.

There exists **one** flux F with all the following properties.

* For every chosen P and every 0 ≤ n ≤ N,
  `(T F 1)^[n] P = (T F0 1)^[n] P` as functions on ℤ. This includes every
  integer site at once.
* F agrees with F0 at all extra queries. A common η < ε bounds
  |F(p,q) − F0(p,q)| for all real p and q, including outside the unit box.
* F is consistent, satisfies `MonoAt F 1` for the conservative slope update
  and vanishes when p ≤ 0 ≤ q.
* `Cost F 1` fails. For some 1/4 < t < 1/2 the [single peak](../peak/Peak.lean)
  of height t at zero lies outside the chosen set. It is nonnegative and
  admissible, with |D P(j)| < 1 everywhere. Its center after one step is
  −(t² − (1/4)²)/2 < 0.

## Why infinitely many sites allow a common perturbation

Set a = 1/4. For summable slopes, convergence to zero along the cofinite
filter gives |D P(j)| ≤ a outside a finite set. If three consecutive slopes
are in [−a,a], monotonicity between the constant triples at −a and a keeps
the updated middle slope there. Thus exceptions can spread by at most one
site per step (`SmallTail.step`). In the finite-range case, each new slope
is the image of a triple from a finite set (`finite_range_step`).

Keep the reference formula and change only its profile. With
x = max(p,0), y = max(−q,0), z = min(x,y,1) and a < b < 1/2, use

    F(p,q) = max(x,y)²/2 + h(z)
    h₀(s) = s − s²/2
    h(s)  = max(h₀(s), min(s − a²/2, h₀(b))).

The profiles agree on [0,a] and [b,1]. Both are nondecreasing and
1-Lipschitz on [0,1], giving a global flux difference at most b − a.
A site with |D P(j)| ≤ a automatically has z ≤ a. The remaining sites
produce only finitely many distinct pairs in either case. For all b
sufficiently close to a from above, each such pair has unchanged flux.

`eventually_iterate` applies this argument inductively to reference rows.
Finite intersections over initial data, times and extra queries still
allow b − a < ε. The proof includes time one even for N = 0 to ensure
the losing peak is outside the initial set. At t = (a+b)/2 the affine term
is active because a+b ≤ 1. It raises the flux at (t,−t) by (t² − a²)/2,
which gives the stated loss by `peak_loss`.

The flux may depend on all the chosen data, the horizon and ε. The result
concerns exact real arithmetic at ratio one. It gives no guarantee for
unbounded time, arbitrary infinite test families or other ratios. It
does not model adaptive algorithms, floating-point arithmetic or membership
in the checker's expression language.

## Offline replay

From the repository root run
`bash research/numspec-semantics/primitive/trajectories/check.sh`.
The script uses the pinned toolchain and prebuilt libraries under
`lean/.lake/packages` or an absolute, colon-separated `LEAN_PATH` override.
It checks the five fragments together with
`lean -j1 -DwarningAsError=true --stdin` and compares the theorem reports
against exactly `propext`, `Classical.choice` and `Quot.sound`.
