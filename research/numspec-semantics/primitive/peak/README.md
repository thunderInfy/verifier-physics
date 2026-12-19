# A monotone Burgers update that lowers a primitive peak

[Peak.lean](Peak.lean) uses the [parent definitions](../Primitive.lean).
For each λ > 0 set R = 1/λ, x = max(p, 0), y = max(−q, 0) and take

    Fλ(p,q) = G(x,y) = max(x,y)²/2 + R min(x,y).

The flux depends on λ. We prove `Consistent (F λ)` on all real states and
`MonoAt (F λ) λ` for every ordered pair of triples in the closed box
[−R,R]³. Whether one fixed flux monotone at every ratio must satisfy
`Cost` remains outside this result.

## Why the update is monotone

When p = q the inputs of G are |p| and 0 in some order, so Fλ(p,p) = p²/2.
On [0,R]²,
raising one input by h ≥ 0 raises the maximum and minimum by nonnegative
amounts summing to h. The change in half the squared maximum is its
increment times the average of the two maxima, at most R times that
increment. Hence G increases by at most Rh, including across the diagonal.

Write z⁺ = max(z,0) and z⁻ = max(−z,0). Raising the outer states can only
increase the update. Raising the center from b to B increases the outgoing
flux minus the incoming flux by at most R[(B⁺−b⁺)+(b⁻−B⁻)] = R(B−b).
Multiplication by λ leaves at most B−b, exactly the available center change.

## The lost lower bound

As in the [parent discussion](../README.md), see Ignat, Pozo & Zuazua,
[arXiv:1306.4831v3](https://arxiv.org/pdf/1306.4831v3), Theorem 2.1,
pp. 7–9, equations (2.13a,b). For p ≤ 0 ≤ q both inputs vanish, giving
(2.13a). For every 0 < t ≤ R, the admissible slopes (t,−t) give

    t − λ Fλ(t,−t) = t − λ(t²/2 + Rt) = −λt²/2 < 0.

This violates (2.13b) and the upper inequality of `Cost`. Take P on ℤ
equal to t at 0 and zero elsewhere. It is admissible and nonnegative,
but `T (F λ) λ P 0` equals the negative value above. Thus zero ceases
to be a global lower bound, even at t = R/2 with every λ|D P j| < 1.
The parent's Lax–Friedrichs valley gains a lower bound and fails (2.13a).

## Offline replay

From the repository root with the pinned Lean toolchain and prebuilt
packages, run

```bash
bash research/numspec-semantics/primitive/peak/check.sh
```

Set `LEAN_PATH` to absolute package library paths or use the defaults
under `lean/.lake/packages`. The driver checks Checker, Primitive and Peak
in one `lean -j1 -DwarningAsError=true --stdin` invocation. Every named
theorem's axiom report must match exactly `propext`, `Classical.choice`
and `Quot.sound`.
