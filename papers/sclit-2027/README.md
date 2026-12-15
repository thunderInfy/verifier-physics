# Specifying and Verifying Properties of Numerical Schemes

Aditya Rastogi, Quetic · SCLIT 2027

[Read the supplementary material (PDF, 16 pages)](claim_kinds_supplement.pdf) · [LaTeX source](supplement.tex)

The paper links to the checker on page 1 and to this edition of the supplement on page 2. A local build writes `supplement.pdf` separately so it preserves the published copy.

## Compile the paper and supplement

For Overleaf, upload the contents of `papers/sclit-2027/` as a project, choose **XeLaTeX**, and select `paper.tex` as the main document. Select `supplement.tex` to build the supplement separately.

For a local build, run the following command from `papers/sclit-2027/`.

```sh
bash build.sh
```

The script uses XeLaTeX and BibTeX. It checks for missing references, missing characters and typesetting overflows. If Poppler's `pdfinfo` is available, it also checks the six-page limit for the paper. The project includes all seven supplementary tables. TikZ draws both figures during compilation. Compiling requires no network access or Python installation.

| Source | Build command | Output | Submission filename | Pages |
| --- | --- | --- | --- | --- |
| `paper.tex` | `bash build.sh paper` | `paper.pdf` | `claim_kinds_sclit_2027.pdf` | 6 |
| `supplement.tex` | `bash build.sh supplement` | `supplement.pdf` | `claim_kinds_supplement.pdf` | 16 |

The local build used XeTeX from TeX Live 2025, the `acmart` class v2.22 with the `sigconf` option, and the `ACM-Reference-Format` BibTeX style. The supplement uses Libertine, Libertinus Math and Inconsolata. A full TeX Live installation supplies these dependencies. Font and class versions can affect pagination.

## File guide

- `settings.tex` holds the shared title, affiliation, contact details and repository revision. `common.tex` defines shared commands.
- `paper.tex` contains the abstract, Sections 1–3, the code footer and both figure captions. Sections 4, 5 and 6–8 are in `rusanov.tex`, `evaluation.tex` and `discussion.tex`, respectively. The bibliography uses `references.bib`.
- Figure 1 uses `figures/statement.tex` on page 2. Figure 2 uses `figures/rusanov-bounds.tex` on page 3. Both use the TikZ styles in `figures/common.tex`.
- `supplement.tex` includes the `supp-*.tex` files and the seven generated tables in `tables/`.

This review copy omits the ACM reference block and copyright notice. The class may warn about the reference block and final-column balancing. For publication, follow the venue's production and rights instructions and recheck pagination.

## Optional data checks

Section H of the supplement gives the reproduction guide. The paper links to the [public repository](https://github.com/thunderInfy/verifier-physics) in the page 1 footer. The supplement identifies the [snapshot containing the results](https://github.com/thunderInfy/verifier-physics/tree/d95dd93238ca7dce9dbd975f4f0ad31a95df5534).

To regenerate the supplementary tables and check the paper against the archived outputs, extract the pinned revision from a clone with full history. Run these commands from `papers/sclit-2027/`.

```sh
snapshot=$(mktemp -d)
git -C ../.. archive d95dd93238ca7dce9dbd975f4f0ad31a95df5534 | tar -x -C "$snapshot"
python3 refresh_tables.py "$snapshot"
bash build.sh
```

The script uses the Python standard library with assertions enabled. It checks Tables 2 and 3, the counts in Section 5.3 and four counterexamples in Supplement A. It reads recorded experiment outputs. Instructions for rerunning the solver and Lean experiments are in the linked protocols.

The file `burgers.json` matches the example in Section 2.1. The file `local.json` matches the example in Supplement H. From a configured checkout of the checker, run `uv run python -m physverify.schemes path/to/local.json`. The package name follows the archived implementation. The expected refutation at a CFL bound of 1/2 produces exit status 1.
