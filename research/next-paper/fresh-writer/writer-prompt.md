# Lean statements for scheme specs

The folder holds a table of tasks, `tasks.md`, and the files it refers to:

- `common/specs/<id>.json`: one scheme spec per task id;
- `common/spec-format-excerpt.md`: what the fields of a spec mean;
- `common/claimkinds-excerpt.md`: what each claim kind means;
- `common/functions.md`: the functions a spec may use;
- `common/lib/PhysVerify/Scheme.lean`: the Lean 4 module whose definitions the statements use;
- `schema.md`: the output format.

For each id of `tasks.md`, write one Lean 4 proposition that states the row's claim kind for the row's spec, or,
where the row's verdict is "fails", states that this claim fails for that spec. Use the definitions of
`common/lib/PhysVerify/Scheme.lean` as `schema.md` says.

The two excerpts give the meaning of the spec fields and of the claim kinds.

The output is `statements.json` alone, in the format of `schema.md`.

Lean is not available here: there is no `lake` and no Lean toolchain, so nothing you write is checked during this
session.
