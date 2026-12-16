# The functions of the spec language

Quoted verbatim from the repository, with file:line: the functions a spec may use in its flux or update, and how each is read.

## Functions: `docs/spec-format.md:234-238`

```text
| Function | Arguments | Read as | In the exact checks |
|---|---|---|---|
| `abs` | 1 | sqrt(x^2) | exact: the state space is split into the cells x >= 0 and x <= 0 |
| `min`, `max` | 2 | (a + b -/+ abs(a - b))/2 | exact, through `abs` |
| `minmod` | 2 | max(0, min(a, b)) + min(0, max(a, b)) | exact, through `abs` |
```
