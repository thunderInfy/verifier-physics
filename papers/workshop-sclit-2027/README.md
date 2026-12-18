# Specifying and Verifying Properties of Numerical Schemes (SCLIT 2027)

This Workshop reading copy is based on the [canonical SCLIT project at
`c5b59c05`](https://github.com/thunderInfy/verifier-physics/tree/c5b59c05ce0aa29e2049d328cf2c46c1ba03a4b6/papers/sclit-2027).
That project includes the supplement and its sources. This directory
contains the paper and both TikZ figures. Page 2 links to the supplement.

## Differences from the original

- Workshop builds `main.tex` from the original `paper.tex`. The first comment
  provides a literal title for the Workshop index. The page 2 footer uses
  `\endgraf` for the paragraph break after the supplement link because the
  bundled `fancyhdr` rejects a literal `\par` there.
- Section 6 cites [*Shock with Confidence*](https://doi.org/10.48550/arXiv.2503.13877)
  by title. The bibliography retains the full title, year, DOI and
  [arXiv identifier](https://arxiv.org/abs/2503.13877). BibTeX warns about
  the omitted author field and uses the short title as the sorting key.
  This changes the reference order and citation numbers.
- Tectonic 0.17.0 with `acmart` 1.83 produces seven pages, with references
  continuing onto page 7. The canonical project reports six pages with
  XeLaTeX and `acmart` 2.22.

## Reproduce the Workshop build

From the repository root, extract only the committed reading copy and
compile it in isolation.

```sh
tmp=$(mktemp -d)
git archive HEAD papers/workshop-sclit-2027 | tar -x -C "$tmp"
cd "$tmp/papers/workshop-sclit-2027" || exit 1
tectonic -X compile main.tex
```
