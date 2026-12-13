# G1-enc referee bundle (staged, not run)

Inputs for a blind referee of the deep-embedding Lean statements behind 24 VERIFIED verdicts on main: every
VERIFIED verdict in MAIN_STORE (`papers/scheme-claims/lean_measured_key_60c39062c670.json`) whose claim kind is
`del_equations` (2), `discrete_momentum_conserved` (5), `update_conserves` (10) or `update_conserves_order_p` (7).
See `research/next-paper/inventory.md`, the note "G1 through a meaning theorem". The referee is to be a Codex
session in the clean room. It sees only the files in `files.txt`. Its brief is `prompt.md`, and its output is one
file, `review.json`.

Nothing here has been run by a referee yet.

## How it was made

`stage.py` (in this folder) writes everything except this README's prose and `prompt.md`:

    uv run python research/next-paper/g1enc-referee/stage.py           # (re)write the bundle
    uv run python research/next-paper/g1enc-referee/stage.py --check   # exit 1 if anything here differs

It reads the repository and writes only in this folder. It runs no Lean. Each statement is obtained by two routes,
and the script stops unless they agree:

1. **Replay against the store.** For each spec, the checker's own Lean path (the `judged` unit of
   `papers/scheme-claims/measure_lean.py`, which calls `physverify.variational.judge_file`) runs under
   `measure_lean.Replay` on MAIN_STORE, which answers every Lean call from the store by the sha of the theorem file.
   The script captures each file's text and checks three things: no theorem is missing from the store; the
   (name, sha) list equals the one the store records for that spec, in order; and the replayed verdicts equal the
   store's. So part 1 of each statement file is the text Lean accepted.
2. **The writer.** `physverify.variational.statement("verified", I, c)` on the freshly loaded spec must equal the
   statement cut out of the replayed file. Each named piece in part 2 (`update_terms`, `lean_terms`, `lean_laws`,
   `Kernel.lean_prog`, `order_remainder_lean`) must occur verbatim in it.

For every unit, the Lean key recorded with the spec in MAIN_STORE equals `measure_lean.lean_key()` at this commit
(`units.json`, `unit_key_matches_head`).

Part 3 of each statement file (the claim) is written by `claim_text` in the script from the meaning theorem's
statement. It is our transcription, not something Lean checked, and the referee is asked to check it. Part 4 is
printed by the script's own reader of the Lean `Expr` syntax (`Dec`, written from the Lean constructors, not from
the Python writer's data). It too is an aid that the referee is told not to trust.

## Files

- `statements/<tag>.lean` (24): tag = `{ker|var}-<spec stem>-c<claim index>-{del|dmom|upd|ord}`.
- `specs/{variational,kernels}/*.json` (12): byte-identical copies of `benchmark/{variational,kernels}/*.json`.
- `lib/PhysVerify/`: verbatim copies of `Expr.lean`, `Discrete.lean`, `Update.lean`, `Kernel.lean` and
  `UpdateOrder.lean`. Excerpts: `Deriv.lean` lines 1-99 (vars, dir, diffOK, physOK, deriv) and `EulerLagrange.lean`
  lines 1-62 and 144-177 (NoAccel, Claims, PhysOK; the continuous-layer certificates sit next to them and are left
  in). Trimmed: the rest of Deriv.lean and EulerLagrange.lean (proofs of the chain rule, continuity and the
  continuous-layer meaning theorems, about 530 lines), and every other library file.
- `claimkinds-excerpt.md`: `physverify/claimkinds.py:9-16` and `:371-395` (the four kinds), plus the printed
  meaning texts `physverify/variational.py:272-308` and `physverify/kernel.py:100-119`.
- `spec-format-excerpt.md`: how a spec file is read (`physverify/variational.py:8-35, 116-127, 563-578, 653-658`,
  `physverify/kernel.py:4-19, 54-61`, the expression parser `physverify/expr.py:37-163`). The brief asks for this
  list, but without these conventions the referee would have to guess what `x_2`, the implicit `h > 0` or a
  multi-step `update` mean.
- `files.txt`: the `--file` list (repo-relative, so the clean room takes them from main; this folder is
  gitignored and committed with `git add -f`). `prompt.md` is not in it. It is the brief.
- `units.json`: the unit list with the store's theorem sha per unit (not given to the referee).
- `SHA256SUMS`, `stage.py`, this README: not given to the referee.

## To run it (not done here)

After merge, something like:

    office spawn --clean --codex --title "G1-enc referee" --output review.json \
        --task-file research/next-paper/g1enc-referee/prompt.md \
        $(sed 's/^/--file /' research/next-paper/g1enc-referee/files.txt)

The clean room places repo-relative files at `/work/<path>`, which is what `prompt.md` assumes. `--save-as` would
commit `review.json` to the worker's branch.

## Checksums

<!-- sha256 begin -->
Referee bundle (files.txt): 50 files, 236301 bytes. SHA-256 of every file in this folder but README.md and SHA256SUMS (the same list is in SHA256SUMS):

```
9738b6ab2f70d567de19a7ff485eb8fe8616fb0cd6fcfd900e4e6adfbd62baba  claimkinds-excerpt.md
ea164df27991867f0978a3a1c8a83c186827ee5c3735b4178b8cbb6d0dfff644  files.txt
55e0f80574826a50a9919a1d2ae33d9599df28cff94f94626d0c5de3f5343ded  lib/PhysVerify/Deriv.excerpt.lean
b1a63782b191a86baf6f712128bcf5d0cacf2873c6d546ce235e2abe840b78d4  lib/PhysVerify/Discrete.lean
d85a92d2f11cdc7230f6545a2cb7ac1078a611ea762e45b5784211f29f0337b9  lib/PhysVerify/EulerLagrange.excerpt.lean
314070a64bff84ad36ea93955221121b42d8b55128f690beace3a5f28ee21614  lib/PhysVerify/Expr.lean
364ba379141fec8abb585a2a4d6aa691f91e6209ac0e218606fd83a49aef4f93  lib/PhysVerify/Kernel.lean
d51eadf2367bec251308e93c5d4b1e85095d359e343e555c079acff4c15bcdf4  lib/PhysVerify/Update.lean
b5b2102b023c2ade7efbe73968319cfc2648bb28934236d8d24163d8c26812ec  lib/PhysVerify/UpdateOrder.lean
6b694ce7aaaccc16220f3a9936376b74f2fbe57994873ad18b73ee50208d54cd  prompt.md
c1a39e8cace8a635b8bb0dd17cd93a509d44310031b4f2af415000acb0a6b30d  spec-format-excerpt.md
d868dffb40a4c34d314f45aa5bf99c2b8344569676d57efa25622245fe0adda9  specs/kernels/central-quartic-adjoint-symplectic-euler.json
61391ea28e1f0851d60d189b829ad13cd0ab23f6a706b573436097cb6c5f52a3  specs/kernels/central-quartic-explicit-euler.json
2f2bf7a85d4f888ed8ffdfeed90a5f085f067b30cd2b1c53c0a4bd104a9cb843  specs/kernels/central-quartic-symplectic-euler.json
780ac909366185a661c120f37579922bcf9712994c3eaa6b671bbab6fd4d07a8  specs/kernels/central-quartic-verlet.json
38e7e6cc5d4dee9a35228e5b9c863b40044aa3875cc5aecd9a727d90a0d76a08  specs/kernels/oscillator-adjoint-symplectic-euler.json
e8bac58c73cf627fd035b039c012472e929bf5540c408b62895bf76052b8ea2b  specs/kernels/oscillator-implicit-midpoint.json
69b72a414a17bfc99aeaa7ad3d58d5f6c141df83f404ba28c98269ea5b740592  specs/kernels/oscillator-symplectic-euler.json
04b26076c5053b18f051c1b605763fe53b5c3e313ab3977c5174eff1bd5fd02e  specs/variational/central-quartic-explicit-euler.json
1b93dd1bd179ee79afc28e256bae6bd1a76b8108f5e93006755221693ce72f78  specs/variational/central-quartic-symplectic-euler.json
0c080ca67327190645daac7f13309ed4c2bae27087ac5ccb709a66621666d4bf  specs/variational/central-quartic-trapezoid.json
a7ed616eac872c9398ffb4b4ed493f7427d1612c7b76d7d268dab41fb7fe8894  specs/variational/central-quartic-verlet.json
a3b570e38c3c541d9087360a14c9db021ebecfde6bccffacedeef3212f0d1576  specs/variational/free-particle-2d.json
6ab5e10875732f6f188682af09e5ce3b48ccc81a3061b8a62600cbce542baa96  specs/variational/kepler-trapezoid.json
0fb28e01ab9fced278153e4f75c994797f182c5a2e603d6f58bf36ebc85fff86  specs/variational/oscillator-implicit-midpoint-map.json
ef5ac0d92677ed6162583026cafe32280e20a92d0227d2e685b8955751253392  specs/variational/oscillator-midpoint.json
6f1e12b309d9156a6321837bfcaf74d4f4ce3cf9baaded3f84f9d24f755e934a  specs/variational/oscillator-rectangle-rule.json
8f9a1609e7583479581b0c930cce62189a84bd43731b182773c6f27ab8df0139  specs/variational/oscillator-symplectic-euler-map.json
6cd608e1ed375bbde9b342363136131164ed3dd02dd0f02782a5e3110b8453d4  stage.py
46a40c85802675ea02959f32b97b8a3703a7b4e028c3c8339828f37b81a2f09e  statements/ker-central-quartic-adjoint-symplectic-euler-c0-upd.lean
0e82a97721b5bd352732087d9853600a05d872e5911384a77f3a4899af62631a  statements/ker-central-quartic-adjoint-symplectic-euler-c2-ord.lean
780a9fcebb61913d84dfc6179f29719454aef9ea0fe45bc38faf6642cbaf28f5  statements/ker-central-quartic-explicit-euler-c1-ord.lean
beadf323dc932f9da02f41562d8df02b4f74dbf9584b777d5f6da67dbcbbe430  statements/ker-central-quartic-symplectic-euler-c0-upd.lean
baf47658bc4a26b49d02ffe56967ef28d82c11de2edfa0f541d6f722ba1fb5c8  statements/ker-central-quartic-verlet-c0-upd.lean
de8865b6046a2c7abcfe76caa69a21341f3b141f96f1003ba736ee6205bdfcef  statements/ker-central-quartic-verlet-c1-ord.lean
db9b51d05b074ad1135f4ee8ff9a512e4a86325c6ceca7b4268f5f0c21036a26  statements/ker-oscillator-adjoint-symplectic-euler-c1-upd.lean
fd0aa3459997470f22c371159d209a49020e775362927f72ecc89a26ae7f8e1c  statements/ker-oscillator-implicit-midpoint-c0-upd.lean
301c5b07d0a0694c92de1982d520b9b526d0c38a8f110623c32593be14dde49e  statements/ker-oscillator-symplectic-euler-c1-upd.lean
f8ff150d7a46e422ffe0ff7a8a14725e7c45b8e3b44c20442f91a50d59da12fb  statements/ker-oscillator-symplectic-euler-c2-ord.lean
c501f2434d53e0b723b53703fc83fe143e2fd5b38cf8f02b7611e49d36eef839  statements/var-central-quartic-explicit-euler-c1-ord.lean
ab2bc15e7773c3f7824448e6907a7171df6bbaaeae991eea9a9e753b8c295da1  statements/var-central-quartic-symplectic-euler-c0-upd.lean
7f9463730bca0b29f23c075df7e66b7086136cb0d3a4f30a2fc8907b08b3984c  statements/var-central-quartic-trapezoid-c0-dmom.lean
9f04fe2f0f9018e9fb3e5483e6e68245d476d02a138e8a7d37088307de81f32d  statements/var-central-quartic-verlet-c0-upd.lean
5fef26e4aa65cb21ab7971980388fd060ee3420194153855ed8bf65eef264cd4  statements/var-central-quartic-verlet-c1-ord.lean
bb2df8014654f37cd1db8ecc1ce669d7b1390bf488d15beaf63898230ed6cd31  statements/var-free-particle-2d-c0-dmom.lean
f29ccd3d64052b54f08786ff9fdf8359f939f47e9af4e7413769d63c454051a6  statements/var-free-particle-2d-c1-dmom.lean
eaa27d51a34d776dc846e81681f6894582db750c70861b6046f98ca5bef0b8b0  statements/var-kepler-trapezoid-c0-dmom.lean
8aaa3edf1dbd42239671fc33e95ed0f086ac7c97d4d893ab43b5a10488ed3347  statements/var-oscillator-implicit-midpoint-map-c0-upd.lean
30200a3008cfc2ec31327087e9458473e11a92416f644356d9a9104eb94844b1  statements/var-oscillator-midpoint-c0-del.lean
2a3520cd6be0d536763cd7b557cdd471832b2084ffe9154ba558d191bfac4382  statements/var-oscillator-midpoint-c2-dmom.lean
1557a141f723475265be912652ef8f2f3d4bcb52895aa62f5010ac0072b8f04f  statements/var-oscillator-rectangle-rule-c0-del.lean
d0cee6484721ee779af2d3439d7c194f3e9fec3dc4de4e9a05b15742ebf59872  statements/var-oscillator-symplectic-euler-map-c1-upd.lean
8ef051c67d7ced6fc5903aca208b3cb6c794558ce15edba90bbcd0ff56afb00f  statements/var-oscillator-symplectic-euler-map-c2-ord.lean
04ba4185559eceed459adf4730a6c49517c7d5f3d578eb43c11b1a4debf408fd  units.json
```
<!-- sha256 end -->
