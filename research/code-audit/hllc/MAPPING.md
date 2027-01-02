# How to write a mapping file

You have a C file that computes the flux between two gas states with an HLLC Riemann solver. A program will read that C file.
It needs to know which name in the C code is which quantity. You write that down in one JSON file, the mapping. This page is
all you need, together with the C file.

**The one rule.** Record what the declarations, the names and the comments say. Never record what a formula suggests. If a
parameter is called `sl` and the comment says "left wave speed", it is `SL`, whatever the lines below do with it. If the
declarations, names and comments do not settle a role, do not guess silently: write the best reading the names allow, and
say in `notes` what is open and why. Do not change the C file. There is one exception, under `floors`: there you look at whether
the code replaces a small input or only compares it.

The mapping holds names and positions only. It has no place for a formula or for an opinion about the code. A key that is
not on this page is not accepted, and neither is a key that appears twice.

## The quantities

The gas has density rho, a velocity with two components, pressure p and total energy E per volume. A face lies between a
left and a right state and is normal to one of two fixed axes, 0 and 1. The solver uses three wave speeds.

Code names the two components of a velocity or a momentum in one of two ways, and each has its own names here:

- by fixed axes: `u0` is always the velocity along axis 0 (often called x), whatever face is computed;
- by the face: `un` is the velocity normal to the face, and `ut` the one along the face (transverse). At a face normal to axis 1,
  `un` is the velocity along axis 1.

| name | meaning |
|---|---|
| `rho`, `u0`, `u1`, `p` | density, velocity along axis 0, velocity along axis 1, pressure |
| `rho`, `un`, `ut`, `p` | density, velocity normal to the face, transverse velocity, pressure |
| `rho`, `m0`, `m1`, `E` | density, momentum along axis 0, momentum along axis 1, total energy: a conserved state, or the four fluxes |
| `rho`, `mn`, `mt`, `E` | the same with the momentum normal to the face and the transverse momentum |
| `left`, `right` | the state on each side of the face |
| `SL`, `S*`, `SR` | speed of the left wave, of the middle wave (the contact), of the right wave |
| `direction` | an integer argument that says to which axis the face is normal, as a number or as an index into an array |
| `transverse` | an integer argument that says the same for the other axis, the one along the face; only beside a `direction` |
| `position` | the place x/t at which the solution is sampled; many codes have none and always use 0 |
| `flux`, `state` | the result: a flux, or a gas state |

If the code has no direction argument because it always works along the normal of the face, use `un`, `ut`, `mn`, `mt`. There
`u0`, `u1`, `m0`, `m1` mean the same, because the face then counts as normal to axis 0.

## Top-level keys

| key | required | meaning |
|---|---|---|
| `file` | yes | the C file, relative to the folder of the mapping |
| `entry` | yes | the function that is called for one face and returns the flux; see "Functions" |
| `state` | yes | members of the state struct or elements of the state array, and which quantity each is; or `"none"` |
| `flux` | yes | the same for the flux: one each of `rho`, `m0`, `m1`, `E`, or of `rho`, `mn`, `mt`, `E`; or `"none"` |
| `directions` | yes | the two integers that mean "normal to axis 0" and "normal to axis 1" in the direction argument of the entry function, in this order, such as `[0, 1]` or `[1, 2]`; `"none"` if there is no direction argument |
| `pieces` | yes | the functions that do the parts of the work; see "Functions" |
| `g` | yes | the ratio of specific heats used by the code |
| `floors` | yes | the values that the code puts in place of smaller inputs; `"none"` if it does not do that |
| `sources` | no | list of the other C files that are needed |
| `include` | no | list of folders with header files |
| `defines` | no | list of macros set on the compiler's command line: `"NAME"` or `"NAME=VALUE"` |
| `cflags` | no | list of those build flags that change what a floating-point operation may mean; see "Build flags" |
| `build` | no | list of all flags the code is really compiled with; see "Build flags" |
| `notes` | no | a text, or a list of texts, for people. It is printed and changes nothing else |

**`state`** and **`flux`** describe members, not arguments: `{"rho": "rho", "vel[0]": "u0", "vel[1]": "u1", "pres": "p"}`.
A state has `rho, u0, u1, p` or `rho, un, ut, p` or `rho, m0, m1, E` or `rho, mn, mt, E`: all four of one row, each once. For an array, write the elements as `"[0]"`,
`"[1]"` and so on. If the code passes states or fluxes as plain numbers, write `"none"` here and give each argument its own
role (below). If one function uses another layout, give that function its own `state` or `flux` key.

**`g`** and the floors are written as text, so that they stay exact: `"7/5"`, `"5/3"`, `"0.001"`. Take the number from the
definition in the code: for `1.4f` write `"7/5"`, for `5.0f / 3.0f` write `"5/3"`. `g` is larger than 1.
If the code has a decimal that stands for a simple fraction (5/3, 7/5, 4/3), ask whether both are the same machine number in the type of the
literal: float with an f, double without. If they are, write the fraction: `"5/3"` for `1.6666666666666667f`. If they are not, write the decimal as
it stands in the code: `"1.6666667"` for `1.6666667f`, and `"1.666666666667"` for `1.666666666667` without f. See "Decimals that are gamma as
a machine number" in PROPERTIES.md.

**`floors`** has any of the keys `rho`, `u`, `p`, each with a positive number: `{"rho": "0.001", "p": "0.0001"}`. Leave out
what has no floor. Only list a floor of an input state. If the code has another small constant, say so in `notes`.

- A floor is a value that the code puts in place of a smaller input, and then computes on with. For `rho` and `p` the value put
  in is the floor itself: `fmaxf(rho, 0.001f)`, or `if (rho < 0.001f) rho = 0.001f;`. For `u`, a velocity whose size is below
  the floor is replaced.
- A threshold is not a floor. There the code only compares an input with a small number, and then takes another route or calls
  the state empty: `if (rho < 0.001f) return 1;`. Leave it out of `floors`. Write it in `notes`, with its value and what the
  name or the comment says about it.
- If the code does both, list the floor in `floors` and the threshold in `notes`, even if the two numbers are equal.
- If a small `rho` or `p` is replaced by something other than the number it is compared with, that is not a floor either. Write in
  `notes` what is compared and what is put in its place.

A name such as `RHO_MIN` does not say which of these it is. So this is the one place where you look at the lines of a function
and not only at declarations, names and comments. Look only at whether the input is replaced or just compared. Do not judge
whether that is right, and do not take a role from it.

## Functions

`entry` and each piece have this form:

    {"function": "name in the C file", "arguments": {"parameter": "role", ...}, "absent": ["role", ...],
     "directions": [1, 2]}

*Every* parameter of the function gets a role in `arguments`. `absent` lists the roles that belong to this kind of function
but that it does not have. Leave `absent` out if nothing is missing. No role is given twice in one function, and a role is
never both given and absent. The entry function and the pieces are all different functions.
`directions` is for a piece whose direction argument has other values than that of the entry function; see "Direction,
normal and transverse". Leave it out otherwise. The entry function does not have it.

| function | required | roles it reads | roles it writes |
|---|---|---|---|
| `entry` | yes | `left`, `right`, `direction`, `position` | `flux` |
| `estimator`: computes the wave speeds | yes | `left`, `right`, `direction` | `SL`, `S*`, `SR` |
| `sampler`: chooses the region and gives the flux | yes | `left`, `right`, `direction`, `position`, `SL`, `S*`, `SR` | `flux` |
| `vacuum_test`: says whether a vacuum opens between the states | yes, or `"none"` | `left`, `right`, `direction` | nothing; it returns an `int` |
| `vacuum_solution`: the solution with a vacuum | yes, or `"none"` | `left`, `right`, `direction`, `position` | `flux` or `state` |
| `state_to_flux`: turns a gas state into its flux | only if the vacuum solution writes a `state` | `state`, `direction` | `flux` |

- Write `"vacuum_test": "none"` and `"vacuum_solution": "none"` if the code has no such function.
- `vacuum_test` has one more key, `returns`: `"1=vacuum"` if a result other than 0 means that there is a vacuum, `"0=vacuum"` if the
  result 0 means it. The name and the comment of the function say which.
- `direction`, `position` and `S*` can be absent. For the estimator and the vacuum test, the velocities `left.u0`, `left.u1`,
  `right.u0`, `right.u1` can be absent too; or `left.un`, `left.ut`, `right.un`, `right.ut`, if the function gets these.
- `transverse` can stand wherever `direction` stands in the table. It is never listed in `absent`.

**How to write the arguments.**

- A pointer to a struct, or an array, that holds a whole state or flux: `"ql": "left"`, `"out": "flux"`. Its members come from
  the top-level `state` or `flux`.
- A plain number: `"rl": "left.rho"`, `"ul": "left.u0"`, `"pr": "right.p"`, `"f0": "flux.rho"`, `"s_left": "SL"`.
- One member of a struct, or one element of an array: `"w.left": "SL"`, `"speed[0]": "SL"`. Then give a role to every member.
- What a function writes, it writes through a pointer or array parameter, itself or in a function that it calls; `const` need not
  be there. You do not have to look for this in the code: take the roles from the declarations, names and comments as always.
  A mapping is refused if a role that is read is written by the code, or a role that is written never is.
- `"other"` is for an input of a piece that is none of the roles above and that the entry function computes from its own
  arguments, such as a sound speed. Several arguments may be `"other"`. Say in `notes` what the name or comment calls it.
- `"scratch"` is for a pointer or array that the function writes and that is none of the outputs in the table: work space that the
  caller provides (`float work[4]`, "scratch", "may be thrown away"), or a second result beside the one in the table, such as the conserved
  state that a flux function also gives back (`cons *u` beside `cons *f`). It holds only if the function does not need what is in there when
  it is called. Give it to the whole parameter, never to one member or element. Several arguments may be `"scratch"`; the entry function and
  every piece except `vacuum_test` may have them. It does not matter whether the caller uses afterwards what is left there.
  Say in `notes` what the name or comment calls it. The claim is checked: if the function can read a value from before the call, or never
  writes there, the mapping is refused. Do not use it for an argument that you cannot place: an input is never `"scratch"`.

## Direction, normal and transverse

The functions of one code often get the direction in different ways. Describe each function as it is declared. In the
lines below the entry function is `void face(const float l[4], const float r[4], int dir, float f[4])`, `dir` is 0 or 1, and an
array of four holds density, x velocity, y velocity, pressure; so `"directions"` is `[0, 1]` at the top level.

**The direction is an index.** The function gets the place of the normal velocity in the array, here 1 or 2:

    /* k: index of the normal velocity */
    void est(const float l[4], const float r[4], int k, float *sl, float *sm, float *sr);
    ...
    est(l, r, dir + 1, &sl, &sm, &sr);

    "arguments": {"l": "left", "r": "right", "k": "direction", "sl": "SL", "sm": "S*", "sr": "SR"},
    "directions": [1, 2]

`directions` of a piece holds the values its direction argument has where that of the entry function has its first and its
second value. Take them from the comment or the name of the argument, and from the order of the array.

**Both indices are given.** The second one, of the velocity along the face, is `transverse`. It has the other value of the
same pair, so there is nothing more to write:

    /* in, it: index of the normal and of the transverse velocity */
    void est(const float l[4], const float r[4], int in, int it, float *sl, float *sm, float *sr);

    "arguments": {"l": "left", "r": "right", "in": "direction", "it": "transverse", "sl": "SL", "sm": "S*", "sr": "SR"},
    "directions": [1, 2]

**The function gets normal velocities and no direction.** Its roles are `un` and `ut`:

    /* unl, unr: velocities normal to the face */
    void speeds(float rl, float unl, float pl, float rr, float unr, float pr, float *sl, float *sm, float *sr);

    "arguments": {"rl": "left.rho", "unl": "left.un", "pl": "left.p", "rr": "right.rho", "unr": "right.un", "pr": "right.p",
                  "sl": "SL", "sm": "S*", "sr": "SR"},
    "absent": ["left.ut", "right.ut", "direction"]

**The function gets normal and transverse velocities, and a direction as well.** Here the direction only says where the
results go, and `f` has fixed axes:

    /* flux of a gas with normal velocity un and transverse velocity ut */
    void put(int dir, float rho, float un, float ut, float p, float f[4]);

    "arguments": {"dir": "direction", "rho": "state.rho", "un": "state.un", "ut": "state.ut", "p": "state.p", "f": "flux"}

**A state or a flux in the frame of the face.** If a struct or an array holds normal and transverse components, write so in
its layout. If only one function uses this layout, put the layout into that function:

    typedef struct { float rho, un, ut, p; } rotated;

    "state": {"rho": "rho", "un": "un", "ut": "ut", "p": "p"}

**The entry function counts from 1.** If its comment says "1 for x, 2 for y", the top-level key is `"directions": [1, 2]`, and a
piece that gets the same argument needs no key of its own. If a piece gets 0 or 1 there, that piece has `"directions": [0, 1]`.

The direction and the transverse index are the only integers that can be described, and only as arguments of their own. If
a listed function has another integer argument, such as a grid size, or gets the direction inside a struct or an array, no
role fits and the mapping is refused. Then do not choose the nearest role: say in your answer which argument it is.

## Build flags

`build` is the full list of flags from the makefile or the build notes, one string each, such as `["-O0", "-std=c11"]`. Macros
and include folders do not go here; they have their own keys. Leave `build` out if you do not know the flags, and say so in
`notes`.

Three flags change which results the compiler may assume or produce: `-ffinite-math-only`, `-fno-signed-zeros`, `-fsignaling-nans`. If the
build has one of them, put it in `cflags` as well as in `build`.

Some flags are not accepted in `build`, because the compiled program would not do the operations as they are written:
flags that let the compiler fuse or reorder operations (`-ffast-math`, `-Ofast`, `-ffp-contract=fast`), and flags for one
processor (`-march=...`, `-mfma`). If the code is built with one of those, leave it out and write it in `notes`.

## Example

A solver of our own, in one file `flux.c`:

```c
/* Flux between two gas states. All velocities are along the fixed axes x and y. */
#include <math.h>

#define GAM 1.4f         /* ratio of specific heats */
#define RHO_MIN 0.0001f  /* smallest density we allow */

typedef struct {
  float dens;
  float vel[2]; /* x, y */
  float pres;
} gas;

typedef struct {
  float left, contact, right; /* wave speeds */
} waves;

static float density(const gas *q) { return fmaxf(q->dens, RHO_MIN); }

/* Speeds of the three waves. c_l and c_r are the sound speeds. */
static void wave_speeds(const gas *a, const gas *b, int axis, float c_l, float c_r, waves *w)
{
  float rl = density(a), ul = a->vel[axis];
  float rr = density(b), ur = b->vel[axis];
  float ml, mr;
  w->left = fminf(ul - c_l, ur - c_r);
  w->right = fmaxf(ul + c_l, ur + c_r);
  ml = rl * (w->left - ul);
  mr = rr * (w->right - ur);
  w->contact = (b->pres - a->pres + ml * ul - mr * ur) / (ml - mr);
}

/* Total energy per volume. */
static float energy(const gas *q)
{
  return q->pres / (GAM - 1.0f) + 0.5f * density(q) * (q->vel[0] * q->vel[0] + q->vel[1] * q->vel[1]);
}

/* Flux of the gas on one side. */
static void outside(const gas *q, int axis, float f[4])
{
  float u = q->vel[axis];
  f[0] = density(q) * u;
  f[1] = density(q) * u * q->vel[0];
  f[2] = density(q) * u * q->vel[1];
  f[1 + axis] += q->pres;
  f[3] = u * (energy(q) + q->pres);
}

/* Flux between the wave s of one side and the contact sm. */
static void star(const gas *q, int axis, float s, float sm, float f[4])
{
  int t = 1 - axis;
  float r = density(q), u = q->vel[axis], v = q->vel[t], e = energy(q);
  float m = r * (s - u);
  float rs = m / (s - sm);
  float es = rs * (e / r + (sm - u) * (sm + q->pres / m));
  outside(q, axis, f);
  f[0] += s * (rs - r);
  f[1 + axis] += s * (rs * sm - r * u);
  f[1 + t] += s * (rs * v - r * v);
  f[3] += s * (es - e);
}

/* The flux at the face itself, x/t = 0. sl, sm, sr: left wave, contact, right wave. */
static void pick(const gas *a, const gas *b, int axis, float sl, float sm, float sr, float f[4])
{
  if (sl >= 0.0f) {
    outside(a, axis, f);
  } else if (sr <= 0.0f) {
    outside(b, axis, f);
  } else if (sm >= 0.0f) {
    star(a, axis, sl, sm, f);
  } else {
    star(b, axis, sr, sm, f);
  }
}

/* axis: 0 for a face normal to x, 1 for a face normal to y. f: mass, x momentum, y momentum, energy. */
void face_flux(const gas *a, const gas *b, int axis, float f[4]) /* a: left cell, b: right cell */
{
  waves w;
  float c_l = sqrtf(GAM * a->pres / density(a));
  float c_r = sqrtf(GAM * b->pres / density(b));
  wave_speeds(a, b, axis, c_l, c_r, &w);
  pick(a, b, axis, w.left, w.contact, w.right, f);
}
```

It is built with `gcc -O0 -std=c11 -fno-signed-zeros`. The mapping `map.json`, in the same folder:

```json
{
  "file": "flux.c",
  "entry": {
    "function": "face_flux",
    "arguments": {"a": "left", "b": "right", "axis": "direction", "f": "flux"},
    "absent": ["position"]
  },
  "state": {"dens": "rho", "vel[0]": "u0", "vel[1]": "u1", "pres": "p"},
  "flux": {"[0]": "rho", "[1]": "m0", "[2]": "m1", "[3]": "E"},
  "directions": [0, 1],
  "pieces": {
    "estimator": {
      "function": "wave_speeds",
      "arguments": {"a": "left", "b": "right", "axis": "direction", "c_l": "other", "c_r": "other",
                    "w.left": "SL", "w.contact": "S*", "w.right": "SR"}
    },
    "sampler": {
      "function": "pick",
      "arguments": {"a": "left", "b": "right", "axis": "direction", "sl": "SL", "sm": "S*", "sr": "SR", "f": "flux"},
      "absent": ["position"]
    },
    "vacuum_test": "none",
    "vacuum_solution": "none"
  },
  "g": "7/5",
  "floors": {"rho": "0.0001"},
  "cflags": ["-fno-signed-zeros"],
  "build": ["-O0", "-std=c11", "-fno-signed-zeros"],
  "notes": [
    "c_l and c_r of wave_speeds are called sound speeds in its comment; face_flux computes them.",
    "In wave_speeds and pick nothing says that a is the left state. We took it from the comment at face_flux, where the same names are used."
  ]
}
```

How each entry was found: `dens`, `vel` and `pres` are names, and the comment beside `vel` gives the order of the axes. `axis`
is explained above `face_flux`, and so is the order of the fluxes. Left and right come from the comment beside its
parameters. The speeds are the members of `waves`. There is no sampling position, because the comment says "at the face
itself", so it is listed as absent. `density`, `energy`, `outside` and `star` are helpers of the pieces and are not listed.

If the states were plain numbers, the entry could look like this, with `"state": "none"` and `"flux": "none"`:

    "arguments": {"rl": "left.rho", "ul": "left.u0", "vl": "left.u1", "pl": "left.p",
                  "rr": "right.rho", "ur": "right.u0", "vr": "right.u1", "pr": "right.p",
                  "f0": "flux.rho", "f1": "flux.m0", "f2": "flux.m1", "f3": "flux.E"},
    "absent": ["direction", "position"]

## Before you hand it in

- Every parameter of every listed function has a role, and every role a function lacks is in its `absent`.
- Every role comes from a declaration, a name or a comment. The others are in `notes`.
- Every number in `floors` is put in place of a smaller input. Numbers that are only compared are in `notes`.
- `g`, the floors and the flags come from the code and its build files, not from memory.
