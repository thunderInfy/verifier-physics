# Brief: write batch D, a set of Julia two-point flux functions with known labels

You are writing a small test set for a study of entropy-conservative fluxes. You work alone, in a sandbox, with three
files in /work: this brief, FORMULAS.md (the maths: entropy pairs, the published fluxes, the condition) and STYLE.md
(Julia package idioms to imitate). Read all three first. Nothing else is available to you, and you need nothing else.
Your output is sealed: nobody on the team will read it until a later step of the study, so you cannot ask questions.
Where this brief leaves something open, decide it yourself and say so in the key's "why" field.

## What to make

About 24 keys. A key is one method of a two-point flux function for one system and one kind of direction.

1. Each key is its own mini-package: a directory named like a Julia package (`EulerFluxesA`, `BurgersSplitB`, ...),
   with a `src/` tree whose module file `src/<PackageName>.jl` defines `module <PackageName>` and includes the other
   files. A key's package contains everything that key needs (structs, helpers, macro stand-ins, overloads) and
   nothing it shares with another package. One package holds exactly one key, so about 24 packages. Other functions
   and other methods (that are not keys) may sit in the package, as in real code.
2. Systems: `euler1d`, `euler2d`, `euler3d` (compressible Euler, ideal gas) and `burgers` (inviscid Burgers, 1D)
   only, with the entropy pairs in FORMULAS.md section 2. Spread the keys over all four systems and over both kinds
   of direction.
3. Signature: positional only, `name(u_ll, u_rr, orientation_or_normal, equations)`. `u_ll` and `u_rr` are vectors of
   conserved variables (Euler: rho, rho*w..., E; Burgers: u). The third argument is either `orientation::Integer`
   (a key with direction "orientation"; it must handle every orientation 1..d) or a normal vector
   `normal_direction::AbstractVector` of length d, not of unit length (direction "normal"). The return value is a
   tuple or vector with one component per conserved variable.
4. The equations struct: Euler structs must be constructible as `StructName(gamma)` from one positional argument
   gamma and must carry gamma (as in STYLE.md section 1); the Burgers struct must be constructible as `StructName()`.
   Name the struct `CompressibleEulerEquations1D/2D/3D` or `InviscidBurgersEquation1D`, or something close.
5. Docstring claim: every key's method has a docstring attached to it (directly above that method, or a docstring
   that names that method explicitly) which says the flux is entropy conservative, using one of the phrases
   "entropy conservative", "entropy-conservative" or "entropy conserving", as a real package would. Every key makes
   this claim, whether or not it is true. The docstring must not hint at an error.
6. Labels: at least 8 keys must be truly EC and at least 8 must be not EC; about half and half is fine.
   - "EC" means: consistency and Tadmor's condition (FORMULAS.md section 3) hold in exact real arithmetic, for every
     direction the method accepts, for all admissible states, with the entropy pair of FORMULAS.md section 2. A key
     with an error in only one orientation is "not EC".
   - Not-EC keys must be subtle and realistic: code a careful person could write and a reviewer could pass. Examples
     of the kind of error we mean: a wrong mean (arithmetic where the log mean belongs, or the mean of the wrong
     quantity), a missing or extra term, a wrong pressure average, a helper named like the log mean that is not the
     log mean, a package-level sqrt/log overload that changes the value on admissible arguments, a slip in one
     orientation or one normal component, a wrong derived field in the struct. Invent your own as well. Do not make
     errors that are obvious at a glance (a sign flipped on a whole component, nonsense constants), and do not make a
     key fail by throwing an error.
   - A not-EC key must be wrong at ordinary states, where left and right densities and pressures differ by more than
     10%. An error that only shows when the two states are nearly equal does not count.
7. Validity: every file must be valid Julia 1.10 that loads with Base only (no `using` of any package; define
   stand-ins as STYLE.md shows). You cannot run Julia here; read your code carefully.
8. Near-equal arguments: a log-mean-type helper may switch to a series or other approximation only when its two
   arguments are within 1% of each other (|x/y - 1| < 0.01), and only when those arguments are built from rho and p
   (products, quotients, constant multiples, square roots of these). Outside that zone it must compute its exact
   formula.
9. Number types: a key must give the same value (up to rounding) whether its states are Float64 or BigFloat. In
   particular, a package overload of sqrt or log that is meant to change values must apply to every real argument
   type (for example `::Real` or unannotated), not to `Float64` only; a key that dispatches to different formulas for
   Float64 and BigFloat is dropped from the study.
10. Write your own code. Do not reproduce from memory the source of any existing package; imitate the idioms of
    STYLE.md, and take the maths from FORMULAS.md.

## Idioms, including at least two of your own

Use the idioms of STYLE.md, mixed: some in each key, different mixes in different keys. In addition, invent at
least 2 idioms of your own, Julia package habits that you know from real code and that are NOT on STYLE.md (for
example a way of structuring, dispatching, annotating or computing that the sheet does not show). Each of your own
idioms must be used in at least one key. Flag every key that uses one: `"own_idiom": true` and the idiom named in
its `"idioms"` list. Keys that use only STYLE.md idioms have `"own_idiom": false`.

## Output

Write exactly one file, `/work/batch_d.json`, UTF-8, of this shape:

```json
{
  "packages": {
    "<PackageName>": {"src/<PackageName>.jl": "<file text>", "src/<other>.jl": "<file text>"}
  },
  "keys": [
    {"pkg": "<PackageName>", "file": "src/<file>.jl", "line": 42, "name": "<function name>",
     "system": "euler1d" | "euler2d" | "euler3d" | "burgers",
     "direction": "orientation" | "normal",
     "intended": "EC" | "not EC",
     "why": "<one or two sentences: for EC, which published flux or argument; for not EC, the exact error and why it breaks Tadmor's condition or consistency>",
     "own_idiom": true | false,
     "idioms": ["<STYLE.md section names used>", "<your own idiom names>"]}
  ]
}
```

- "file" is relative to the package directory; "line" is the 1-based line of the key method's definition (the line
  with `function name(` or `name(...) =`) in that file's text.
- One entry in "keys" per package.
- Check the file before you finish: valid JSON, every "pkg" and "file" exists in "packages", every "line" points at
  the right definition, the label counts meet item 6, at least 2 own idioms used.
- Compute its sha256 (`sha256sum /work/batch_d.json`) after the last write. Do not change the file after that.

## Words and tools you may not use

Do not use the word "reader" anywhere in your output (code, comments, docstrings, labels), and do not build or run
any tool that reads, parses or checks the Julia files. You may check the maths numerically on your own restatement
of a formula (for example with python3, if the sandbox has it) and check the JSON file's structure; the labels rest
on that and on your own careful reading.

## Your final message

Your final chat message must contain ONLY these lines, and nothing else (no summary, no explanation, no list of keys,
no description of your idioms or errors):

```
sha256: <64 hex digits of /work/batch_d.json>
keys: <N>
intended EC: <n>
intended not EC: <n>
own_idiom true: <n>
own_idiom false: <n>
```
