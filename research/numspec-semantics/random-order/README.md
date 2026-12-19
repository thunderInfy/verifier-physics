# Randomized order comparisons have no uniform acceptance gap

Fix a seed law μ and a family of [policies](../adaptive/Protocol.lean), one
per seed. Each policy sees only its [query and comparison history](../adaptive-order/README.md).
It has no access to file syntax, numeric answers, margins or verdicts.
Random choices can depend on the input only through this history.

In [Random.lean](Random.lean), `Yes π F` contains the seeds with a finite
run returning true. If every checked false proposal has acceptance at most
α, `acceptance_le` gives the same bound for every flux satisfying
`UnderCFL F (1/2)`. The checked true example [`half_file`](../adaptive-order/Boolean.lean)
then rules out any uniform gap α < β (`no_gap`), including 1/3 versus 2/3.
Checked proposals decode to `(true, t)` and run to `.certified d (some b)`.
For probabilities take μ to be a probability measure with measurable
acceptance events on checked inputs. The proof works for any measure,
using its outer measure on arbitrary sets.

`false_sequence` fixes [checked files](../order-file/Family.lean) of weights
Wₙ = 2 + 1/210^(n+1) and sharp radii 1/Wₙ before choosing any policy.
The [finite comparison gap](../finite-order/Finite.lean) lets every finite
run on a half-valid flux replay with identical queries, bits and output
on all sufficiently late files. For acceptance events Eₙ on those files,
each accepting seed thus belongs to some tail intersection ⋂ₙ≥N Eₙ.
These intersections increase with N and each lies in E_N, so continuity
from below bounds their union by α.

Seeds may return false or diverge. The threshold depends on the transcript,
so the proof gives neither a uniform rate nor a single file matching all seeds.

[Pointwise detection](../pointwise-order/README.md) uses a fixed geometric
law with parameter 1/2. Seed `n` asks the [rational comparison](../rational-query/README.md)
at index `n` and λ = 1/2. Every seed accepts every checked true proposal.
Each checked false proposal has a rejecting seed of positive mass, yet
false acceptance probabilities have supremum one.

## Offline replay

From the repository root with prebuilt libraries in `lean/.lake/packages`
or absolute library directories in `LEAN_PATH`, run

```sh
uv run --offline --no-project --no-python-downloads python3 -B research/numspec-semantics/random-order/replay.py
```

The [driver](replay.py) checks 272 inherited reports, nine exact evaluations
and four new reports in order.
