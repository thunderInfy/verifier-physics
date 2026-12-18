# Sharp Burgers interface viscosity

The [problem](entropy-family.txt) asks for the least constant $r$ making
$\Delta\psi-\Delta v\,F_r(L,R)\ge0$ for all real left and right states.
The [proof](proof.md) covers every even integer $p\ge2$. The worst pair
switches from $(-1,1)$ at $p=2,4$ (bounds $1/3,1/5$) to $(1,t_p)$ with
$0<t_p<1$ from six onward. At six the bound lies strictly between
$0.244970250757065$ and $0.244970250757066$. From six it increases to 1,
the sharp simultaneous constant. The [large-power lemma](rate.md) gives
the first corrections for both state and bound. These statements concern
only the two-state inequality.

## Reproduce from the repository root

Use Python 3.12 with the standard library. The first pipeline replays the
default certificates. The second also checks a strict failure for each
power at $r=1/6$, above the opposite-state threshold $1/7$ at six.

~~~sh
python3 -B -S research/entropy-viscosity/entropy_discovery.py | python3 -B -S research/entropy-viscosity/replay.py
python3 -B -S research/entropy-viscosity/entropy_discovery.py --r 1/6 | python3 -B -S research/entropy-viscosity/replay.py --failures
python3 -B -S research/entropy-viscosity/entropy_discovery.py --self-test
python3 -B -S research/entropy-viscosity/test_replay.py -v
~~~

Both pipelines also print direct evaluations of the original jump for
three rational counterexamples, including $(1,1/4)$ at $p=6,r=1/5$.
The tests run discovery to obtain input, corrupt copies in memory, check
the diagonal and both orders, and refine the enclosures at six.

## What the replay checks

The [original program](entropy_discovery.py) and its `--check` mode
share routines. See [provenance](PROVENANCE.md). The [replay](replay.py)
reads JSON without importing or invoking discovery. It accepts only the
ordered batch `[2,4,6]` with integer `p`, either without parameters or
with `--failures` for the entire $1/6$ batch. Duplicate keys, missing or
extra fields, wrong types and unsupported modes are rejected.

* `N`, `D`, `W` and `negative_transform` are integer arrays in ascending
  degree. With the proof's $A,B$ at $(1,t)$, the replay checks
  $(1-t)^2(N,D)=4(p+1)(A,B)$ at $p+2$ distinct points in $[-1,1]$.
  This determines the identities through degree $p+1$ since $M=1$.
  Thus JSON $N/D=-h_p$, the threshold for $(t,1)$. Its numerator has
  the opposite sign to the proof's $N$. The replay also checks the
  geometric denominator, $N(1)=0$, and `endpoint` at $-1$.
* The same degree argument checks $W=N'D-ND'$ and
  $(1+y)^{2p-4}W(-y/(1+y))$ through degree $2p-4$. The transformed signs
  give decrease on the negative half. The signs of $W$ and
  `first_positive_index` give either decrease throughout or one minimum
  on the positive half by the monomial division argument in the proof
  with signs reversed.
* For that minimum (four and six), `a_bracket` must straddle the root
  on the first dyadic mesh of spacing at most $10^{-12}/4$.
  Bounding signed powers separately encloses $-N/D$ there. Strict
  comparison with the endpoint determines `winners`, including order
  and signed formula. `a_decimal`, `interior_decimal` and
  `least_r_decimal` must match outward rounding to 15 decimal places
  and have width at most $10^{-12}$.
* In failure mode `parameter` must give the requested `r`, Boolean
  `satisfies` false, the expected `L`, `R` (endpoint or bracket midpoint)
  and exact negative `residual` from $v f-q$ and the numerical flux.
  Fractions use reduced strings.

The finite replay relies on the derivation, Python integer and rational
arithmetic, and the implementations. Use trusted local inputs. Other
powers, alternative encodings and arbitrary parameter decisions are
outside its scope.
