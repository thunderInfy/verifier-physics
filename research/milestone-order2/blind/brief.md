# Find the exact step limits of a scheme, with proofs

`scheme.py` in this folder defines one time step of a finite-volume scheme for Burgers' equation u_t + (u^2/2)_x = 0 on a
periodic row of cells. It takes nu = dt/dx, one of four limiters (minmod, superbee, vanleer, mc), and a switch `efix`.
Run it on `fractions.Fraction` inputs and the arithmetic is exact.

Let lam = nu * max|u| over the old cells. Two properties of one step:
- (R) every new cell lies between the smallest and largest of the five old cells i-2, ..., i+2;
- (T) the periodic total variation, sum |u_{i+1} - u_i|, does not increase.

For each property, limiter and efix setting (16 combinations), find the largest constant L such that the property holds for
every periodic data set (any number of cells >= 5) with lam <= L. If no positive L exists, say so.

For each, prove that lam <= L is enough, and prove that L can't be raised: for every L' > L give data with lam <= L' that
breaks the property. Treat the limiters together where one argument covers several. Don't assume that the answers for different
combinations are equal, or that they differ. Write out every case, including cells where the speed changes sign. If you
can't prove something, say which part is only supported by computation. Don't guess.

Write `answer.json`:
{
 "limits": [{"property": "R" or "T", "limiter": "...", "efix": true/false, "L": "p/q or none", "status": "proved" or
   "sufficient half proved" or "sharp half proved" or "computed only"}, ... 16 entries],
 "counterexamples": [{"property": "...", "limiter": "...", "efix": ..., "nu": "p/q", "cells": ["p/q", ...]}, ... one for each
   of the 16, with lam at most L + 1/100, checked by running scheme.py],
 "proof": ["step 1 ...", "step 2 ...", ...],
 "unproved": ["..."]
}
Each script you run should finish in about a minute.
