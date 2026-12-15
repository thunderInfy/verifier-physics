# Provenance of this harness tree

Copied on 2026-12-15 from `research/next-paper/fresh-writer/harness/` at main commit
`4c3b0b7527b95453c8291a4e9a4d789a7f744a02` (source harness tree `fe6463855cf81508c7635931d0a457c62c7080b5`, the
tree frozen under PREREG-S revision 9). Copied: every `.py` file (scripts and tests), `SCORING.md` and `NOTES.md`.
Not copied: `data/`, `controls/`, `controls-v3/`, `controls-v3b/`, `controls-v3c/`, `dryrun/` (the arm S outputs and
the reference data; where this tree needs them it reads them from the frozen tree, read-only, see `CHANGES.md`).

The commit that adds this file is the pure copy: every file below is byte-identical to its source. Every later
change is listed in `CHANGES.md`.

sha256 of each copied file, as copied (= the source file at the commit above):

```
b9c04f67f78d3afb9d11d88e88b74a2b644014816b767fd2fddc95bc643213aa  NOTES.md
3b2878beeac4845ba302fed67191d033645279cbe6c309d4821c3c97b9f29b63  SCORING.md
84afce2e9bcb0a391f762d975729d1d8db901a707dab2a13e48f99949962db75  c3.py
27d5e83bf6bf273b4d44366394dc34da47d7336daa9f07af6c17f0884d02f49d  c4.py
3e0d2cf17d64b091295233c30553a55f53fe0083c28a462a4786ef81bce48f41  controls.py
76864698690fb1c7100f9e0665a9dd0cbb220e9ae47b3cd2eeca41fc2ff7092a  dryrun.py
16a60e4c6d880ac1d9ddef3d95c1bfb900ae4a8e1d37006e19bdd8e701c5fd1f  equiv.py
d64fecaacb13d1f71b3c54f5c86efe34b0204313379a7efbc3b5ba9420939162  leanrun.py
8aae09f4cf0ab888e260ad3a6a98b02668bed73ab9bc64f5de0af7fd4316490f  leanterm.py
47daa5f7c177be163c3373621dbe16050538c2566f39b6c274f264b56c80a2db  mutants.py
748142edbf5fc8af4d47b828f4da580656e1451b198cf93753b709d8d03a4ef5  normalize.py
7124e63873ce371afca08da4a8fc8880b6805b01c05176d33f0e5326169456c3  referee_bundles.py
cad595225f5fadd2d26d8e14173795d6a64b10685e37f793e28fb2e5cd4ade87  reference.py
02081471a5e41758281408daa7d5a9277e4e7f82b33725426cc0272bde4731b5  report.py
5c674e2911e0b8c4e815db4fe248b12711ee3470fac0959289754e0443b3393f  score.py
aa9160dcb08f086ca94071ea12d76205d8a6c3da70c88a1477efd1c630116b32  stage_writer.py
0be951516994d7188f26de465504e5060111f5bad9c2564234779ff8631ffea3  store_units.py
d97f66d07dc49c3f8b5d674b2ce3c3bf96a5f9838dc2a4be78f900337fdb6fe6  structure.py
7e7b0fde67d68ba8bef521ed179b61adda3d34c13b039f9c094e92c81bd01f6e  test_harness.py
de9c960adda515a929cb19f6e1b885c571864f8718d34032a8d6c86586deb23f  test_minmax.py
4a3dd9d2b524b32015a914a2e828b0ef237d1e7b2592d8ab3f8b9a5167b018cd  test_normalize.py
f22675dff936b5b6e43fb8db349d1f5b98eccf7a0f73a095e7997801227bfdd6  test_scoring.py
48a6215457fb283cfc00db117496f48fc25ac65daccd33922fd0afe3e9e2a29f  witness.py
```

Check: `git show 4c3b0b75:research/next-paper/fresh-writer/harness/<file> | sha256sum`.
