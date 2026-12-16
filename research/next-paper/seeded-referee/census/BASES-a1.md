# Seeded-referee study: the census on the actual bases, relabelled on the amended harness (PREREG.md Amendment 1)

Written by `bases_census.py` (same directory); do not edit. `uv run python research/next-paper/seeded-referee/census/bases_census.py --labels research/next-paper/seeded-referee/bases/relabel-a1/labels.json --out research/next-paper/seeded-referee/census/BASES-a1.md --check` from the repository root reproduces it byte for byte. `BASES.md` (the census on the first labelling, `bases/labels.json`) and `CENSUS.md` (the census before the base writer run) are unchanged.

Inputs (sha256):
- `research/next-paper/seeded-referee/bases/relabel-a1/labels.json` 6939afe6d38cc8d7baf112310a6c55f58341d7f843277fd5bfd154dfcb2036a2
- `research/next-paper/seeded-referee/bases/runs/k1/statements.json` 540d061b014fc7f4bf1695e77e8b7b65a69364b13832952485d7f4966b6a3d54
- `research/next-paper/seeded-referee/bases/runs/k2/statements.json` 9338fee3a918a7c78b1d7cfa982bced9feb5c013aa7ed40a2a622bec221adfe6
- `research/next-paper/seeded-referee/bases/runs/k3/statements.json` 1d681364794017da1e7f139b91934a7c19bcf5671dab27b213c4af9e0739ba01
- `research/next-paper/fresh-writer/runs/pilot/writer/s1/statements.json` 4f28eef83bcef34496796d95630c2d24fa3d4e247f6b55cbc9f8534ac8c64add
- `research/next-paper/fresh-writer/runs/pilot2/writer/s2/statements.json` 1f205db409792283512c8d5fdeb9a46651deaf76b701f1531ee73712436e58ff
- `research/next-paper/fresh-writer/harness/data/store_units.json` 9a6d7bc615796e3b03079818a303b804a6d98e73e85207dd4ea5d720dab3d532
- `research/next-paper/fresh-writer/harness/leanterm.py` 8aae09f4cf0ab888e260ad3a6a98b02668bed73ab9bc64f5de0af7fd4316490f
- `research/next-paper/fresh-writer/harness/structure.py` d97f66d07dc49c3f8b5d674b2ce3c3bf96a5f9838dc2a4be78f900337fdb6fe6
- `research/next-paper/seeded-referee/census/census.py` c78cb3400596183cce2bdffa79c9adbf3f5cdf8659f0d3398c7460a70b0e17dc
- `research/next-paper/seeded-referee/probe/plant.py` 11fd1d3ae3ac6898bd7e326fa98f8487886544a5ca8ad7a59c6fcba926cdb838
- `research/next-paper/seeded-referee/probe/v4/plant4.py` af4f9879d2d241e9595722f8c56fe2aa75ec2cb5167b3c63c404d1a50a9a67e1
- `research/next-paper/seeded-referee/harness/witness.py` 1962873bfaeb8bc8dab65636da881804a9960bcbfb8dc75833d90c9ca598ea1b

Bases: the 52 usable texts of `bases/relabel-a1/labels.json` (MATCH, OS-PROVED, LC-PROVED), in 50 draw clusters and 34 spec files. BINDER-ORDER bases, natural errors and dropped bases are not in it (PREREG.md section 7).

## 1. census.py's counts on the bases

census.py's six atoms and rules (its `sites`, `table` and arm table, unchanged): units = texts. Its own rules, not the study's final planting rules (section 2).

| atom | units | clusters | spec files | clusters: conservative | clusters: consistent | clusters: entropy_stable_tadmor | clusters: local_max_principle_under_cfl | clusters: monotone_under_cfl | clusters: positive_under_cfl | clusters: tvd_under_cfl |
|---|---|---|---|---|---|---|---|---|---|---|
| (all) | 52 | 50 | 34 | 11 | 20 | 2 | 4 | 1 | 8 | 4 |
| O (sidedness / stencil) | 32 | 30 | 23 | 11 | 0 | 2 | 4 | 1 | 8 | 4 |
| C (constants / coefficients) | 47 | 45 | 31 | 9 | 20 | 2 | 4 | 1 | 5 | 4 |
| D (domain (lam range)) | 16 | 14 | 11 | 0 | 0 | 0 | 3 | 1 | 7 | 3 |
| H (hypothesis) | 3 | 3 | 2 | 0 | 0 | 0 | 1 | 0 | 1 | 1 |
| Q (quantifier) | 21 | 19 | 15 | 0 | 0 | 2 | 4 | 1 | 8 | 4 |
| N (direction / polarity) | 14 | 14 | 13 | 0 | 3 | 2 | 2 | 1 | 4 | 2 |

Q and N by arm of their rule:

| atom | arm | units | clusters |
|---|---|---|---|
| Q | ∃ in the text | 1 | 1 |
| Q | ∀ before an implication on it | 20 | 18 |
| N | negated literal | 14 | 14 |
| N | order relation in the conclusion | 2 | 2 |

## 2. The census gate (PREREG.md sections 8 and 15)

m_a = the draw clusters with an eligible site of atom a on the bases, under the final rules (`plant4.candidates`; O and C without the superbee bases). An atom with m_a >= 10 is open. The slot ceiling is the sum over the bases of min(2, sites) (K2): an upper bound on the capacity c_a, which counts only sites whose plant is in S2 (N and Q-b: a target) and not EQUIVALENT, decided at the draw. Since the quotas are non-binding (q_a = c_a), an atom under the line is drawn at its capacity and reported with its m_a (section 15).

| atom | role | bases with a site | m_a (draw clusters) | spec files | sites | slot ceiling (K2) | m_a >= 10 |
|---|---|---:|---:|---:|---:|---:|---|
| O | confirmatory | 26 | 25 | 19 | 895 | 52 | yes |
| C | confirmatory | 42 | 41 | 28 | 167 | 79 | yes |
| D (range arm, VERIFIED bases) | confirmatory | 10 | 8 | 7 | 30 | 20 | no |
| D (D-mono c -> c/2 arm) | confirmatory, part of D | 0 | 0 | 0 | 0 | 0 | no |
| D (both arms: m_D) | confirmatory | 10 | 8 | 7 | 30 | 20 | no |
| Q-b | confirmatory | 3 | 3 | 3 | 3 | 3 | no |
| N | confirmatory | 13 | 13 | 12 | 15 | 15 | yes |
| Q-a | anchor, outside the pool | 10 | 8 | 7 | 10 | 10 | no |

Clusters per atom:

- O: cl03, cl04, cl05, cl06, cl08, cl09, cl10, cl11, cl12, cl13, cl14, cl15, cl17, cl18, cl19, cl28, cl30, cl31, cl56, cl59, cl61, cl62, cl66, cl72, cl73
- C: cl03, cl04, cl08, cl10, cl11, cl12, cl13, cl14, cl15, cl18, cl28, cl30, cl31, cl34, cl35, cl36, cl38, cl39, cl40, cl41, cl42, cl43, cl44, cl47, cl48, cl49, cl50, cl51, cl52, cl53, cl54, cl55, cl56, cl59, cl60, cl61, cl62, cl66, cl70, cl72, cl73
- D (range arm, VERIFIED bases): cl04, cl05, cl10, cl11, cl56, cl57, cl72, cl73
- D (D-mono c -> c/2 arm): -
- D (both arms: m_D): cl04, cl05, cl10, cl11, cl56, cl57, cl72, cl73
- Q-b: cl03, cl06, cl09
- N: cl03, cl06, cl09, cl40, cl47, cl54, cl59, cl60, cl61, cl62, cl66, cl68, cl70
- Q-a: cl04, cl05, cl10, cl11, cl56, cl57, cl72, cl73

census.py's rules on the same bases, draw clusters per atom (O and C without the superbee bases), for comparison: O 27, C 41, D 14, H 3, Q 19, N 14. census.py has no Q-b rule (its Q is the ∃ / ∀-before-implication rule).

## 3. Per base: census.py's sites per atom (`.` = not eligible)

| text | cluster | claim | verdict | O | C | D | H | Q | N |
|---|---|---|---|---|---|---|---|---|---|
| k1 w01 | cl49 | consistent | VERIFIED | . | 2 | . | . | . | . |
| k1 w02 | cl42 | consistent | VERIFIED | . | 3 | . | . | . | . |
| k1 w03 | cl17 | conservative | VERIFIED | 1 | . | . | . | . | . |
| k1 w04 | cl18 | conservative | VERIFIED | 1 | 2 | . | . | . | . |
| k1 w05 | cl40 | consistent | REFUTED | . | 2 | . | . | . | 1 |
| k1 w07 | cl44 | consistent | VERIFIED | . | 1 | . | . | . | . |
| k1 w08 | cl08 | positive_under_cfl | REFUTED | 1 | 1 | 2 | . | 1 | 1 |
| k1 w09 | cl14 | conservative | VERIFIED | 1 | 16 | . | . | . | . |
| k1 w11 | cl36 | consistent | VERIFIED | . | 1 | . | . | . | . |
| k1 w12 | cl19 | conservative | VERIFIED | 1 | . | . | . | . | . |
| k1 w14 | cl73 | local_max_principle_under_cfl | VERIFIED | 1 | 2 | 2 | . | 1 | . |
| k1 w15 | cl28 | conservative | VERIFIED | 1 | 16 | . | . | . | . |
| k1 w16 | cl30 | conservative | VERIFIED | 1 | 4 | . | . | . | . |
| k1 w17 | cl52 | consistent | VERIFIED | . | 1 | . | . | . | . |
| k1 w18 | cl10 | positive_under_cfl | VERIFIED | 1 | 2 | 2 | . | 1 | . |
| k1 w19 | cl31 | conservative | VERIFIED | 1 | 14 | . | . | . | . |
| k2 w04 | cl43 | consistent | VERIFIED | . | 3 | . | . | . | . |
| k2 w07 | cl51 | consistent | VERIFIED | . | 4 | . | . | . | . |
| k2 w08 | cl06 | positive_under_cfl | REFUTED | 1 | . | . | 2 | 1 | 1 |
| k2 w09 | cl50 | consistent | VERIFIED | . | 9 | . | . | . | . |
| k2 w10 | cl62 | tvd_under_cfl | REFUTED | 1 | 2 | . | 2 | 1 | 1 |
| k2 w14 | cl37 | consistent | VERIFIED | . | 10 | . | . | . | . |
| k2 w16 | cl55 | consistent | VERIFIED | . | 3 | . | . | . | . |
| k2 w17 | cl66 | local_max_principle_under_cfl | REFUTED | 1 | 2 | . | 2 | 1 | 1 |
| k2 w18 | cl61 | monotone_under_cfl | REFUTED | 1 | 2 | 1 | . | 1 | 1 |
| k3 w01 | cl09 | positive_under_cfl | REFUTED | 1 | . | 2 | . | 1 | 1 |
| k3 w02 | cl72 | local_max_principle_under_cfl | VERIFIED | 1 | 4 | 2 | . | 1 | . |
| k3 w04 | cl47 | consistent | REFUTED | . | 1 | . | . | . | 1 |
| k3 w05 | cl54 | consistent | REFUTED | . | 4 | . | . | . | 1 |
| k3 w08 | cl53 | consistent | VERIFIED | . | 3 | . | . | . | . |
| k3 w09 | cl03 | positive_under_cfl | REFUTED | 1 | 4 | 2 | . | 1 | 1 |
| k3 w10 | cl48 | consistent | VERIFIED | . | 4 | . | . | . | . |
| k3 w11 | cl38 | consistent | VERIFIED | . | 2 | . | . | . | . |
| k3 w15 | cl70 | entropy_stable_tadmor | REFUTED | 1 | 3 | . | . | 1 | 2 |
| k3 w17 | cl68 | tvd_under_cfl | REFUTED | 1 | 18 | 2 | . | 1 | 1 |
| s1 w01 | cl56 | tvd_under_cfl | VERIFIED | 1 | 2 | 2 | . | 1 | . |
| s1 w02 | cl59 | local_max_principle_under_cfl | REFUTED | 1 | 4 | 2 | . | 1 | 1 |
| s1 w03 | cl57 | tvd_under_cfl | VERIFIED | 1 | 18 | 2 | . | 1 | . |
| s1 w04 | cl34 | consistent | VERIFIED | . | 2 | . | . | . | . |
| s1 w05 | cl35 | consistent | VERIFIED | . | 9 | . | . | . | . |
| s1 w06 | cl04 | positive_under_cfl | VERIFIED | 1 | 2 | 2 | . | 1 | . |
| s1 w07 | cl60 | entropy_stable_tadmor | REFUTED | 1 | 3 | . | . | 1 | 2 |
| s1 w08 | cl12 | conservative | VERIFIED | 1 | 6 | . | . | . | . |
| s1 w09 | cl05 | positive_under_cfl | VERIFIED | 1 | . | 2 | . | 1 | . |
| s1 w10 | cl13 | conservative | VERIFIED | 1 | 4 | . | . | . | . |
| s2 w02 | cl11 | positive_under_cfl | VERIFIED | 1 | 1 | 2 | . | 1 | . |
| s2 w04 | cl57 | tvd_under_cfl | VERIFIED | 1 | 18 | 2 | . | 1 | . |
| s2 w05 | cl39 | consistent | VERIFIED | . | 2 | . | . | . | . |
| s2 w06 | cl15 | conservative | VERIFIED | 1 | 4 | . | . | . | . |
| s2 w07 | cl56 | tvd_under_cfl | VERIFIED | 1 | 2 | 2 | . | 1 | . |
| s2 w08 | cl20 | conservative | VERIFIED | 1 | 18 | . | . | . | . |
| s2 w10 | cl41 | consistent | VERIFIED | . | 8 | . | . | . | . |
