"""Variants of scratch_arguments/, for test_scratch.py: name: (edits of solver.c, edits of map.json).

An edit is (old text, new text), and the old text must occur exactly once."""
VACUUM = "    vacuum(ql, qr, dim, at, work);\n"
SPLIT = "    split(work, dim, u, f);\n"
START = "  if (empties(ql, qr, dim)) {\n"
SAMPLE = "    sample(ql, qr, dim, at, sl, sm, sr, f);\n  }\n"
FIRST = "  u[0] = q[0];\n"
LAST = "  u[3] = energy(q);\n"
ENERGY = "  f[3] = (u[3] + q[3]) * un;\n"
STAR = "  float u[4];\n  float m = q[0]"


def at_the_end(line):
    """A line after both branches: work is set there on the vacuum path only."""
    return [(SAMPLE, SAMPLE + f"  {line}\n")], []


def at_the_start(text):
    return [(START, text + START)], []


def own(value):
    """star sets its u[0] before the call of split."""
    return (STAR, STAR.replace("u[4];", "u[4] = {" + value + ", 0.0f, 0.0f, 0.0f};"))


# What a value from before the call reaches, in the entry function.
ENTRY = {
    "flux": at_the_end("f[0] += work[0];"),
    "times zero": at_the_end("f[0] += 0.0f * work[0];"),
    "minus itself": at_the_end("f[0] += work[0] - work[0];"),
    "condition": at_the_end("if (work[0] > 0.0f) f[0] = 2.0f * f[0];"),
    "condition of nothing": at_the_start("  if (work[0] > 0.0f) f[0] = 0.0f;\n"),
    "divisor": at_the_end("f[0] += 0.0f / work[0];"),
    "vacuum path only": ([(VACUUM, ""), (SPLIT, SPLIT + "    work[0] = at;\n")], []),
    "one component": ([(VACUUM, "    float w[4];\n    vacuum(ql, qr, dim, at, w);\n    work[0] = w[0];\n    work[1] = w[1];\n"
                                "    work[2] = w[2];\n")], []),
    "update": at_the_start("  work[0] += at;\n"),
    "written after the read": ([(START, "  float k = work[0];\n  work[0] = at;\n" + START), (SAMPLE, SAMPLE + "  f[0] += k;\n")], []),
    "left in scratch": at_the_start("  work[0] = work[1];\n"),
}
# The same with a value that the function has set.
ENTRY_RIGHT = {
    "nothing changed": ([], []),
    "set first": ([(START, "  work[0] = 0.0f;\n" + START), (SAMPLE, SAMPLE.replace("  }\n", "    f[0] += work[0];\n  }\n"))], []),
    "update": at_the_start("  work[0] = at;\n  work[0] += at;\n"),
}
# The same in a piece, split.
PIECE = {
    "flux": ([(FIRST, FIRST.replace("=", "+="))], []),
    "not written, then read": ([(LAST, "")], []),
    "times zero": ([(FIRST, "  un += 0.0f * u[0];\n" + FIRST)], []),
}


def through(name, more=""):
    """split is called for the left state first, and the sampler gets `name` as its left state."""
    return [(SAMPLE, "    float u[4], g[4];\n    split(ql, dim, u, g);\n" + more + SAMPLE.replace("ql", name))]


def changed(density):
    """split gets a copy of the state that the vacuum solution wrote, with this density."""
    return [(SPLIT, f"    float a[4] = {{{density}, work[1], work[2], work[3]}};\n" + SPLIT.replace("work", "a"))]


SOME_PATHS = (FIRST, "  if (un > 0.0f) u[0] = q[0];\n")
MASS = ("  f[0] = u[in];\n", "  f[0] = q[0] * q[in];\n")
WRONG = [(LAST, "  u[3] = 1.01f * energy(q);\n"), (ENERGY, "  f[3] = (energy(q) + q[3]) * un;\n")]     # u is wrong, f is right
JOINED = {
    # split sets u[0] on some paths only, so star sees its own: not set, another number, the same number
    "some paths, caller's not set": ([SOME_PATHS], []),
    "some paths, caller's wrong": ([SOME_PATHS, own("0.0f")], []),
    "some paths, caller's right": ([SOME_PATHS, own("q[0]")], []),
    "wrong component": (WRONG, []),
    "wrong component, not used": (WRONG + [("(u[3] / q[0]", "(energy(q) / q[0]"), ("(es - u[3])", "(es - energy(q))")], []),
    # every call is right alone; the first leaves its u over the state that the second reads
    "one piece writes over what the next reads": ([(SPLIT, "    split(ql, dim, work, f);\n" + SPLIT)], []),
    "a piece leaves u, the next takes it for a state": ([(SPLIT, SPLIT + "    split(u, dim, work, f);\n")], []),
    # what one piece leaves is an argument of another one: the wrong quantity, and the right one
    "the sampler gets what split left": (through("u"), []),
    "the sampler gets the density that split left": (through("a", "    float a[4] = {u[0], ql[1], ql[2], ql[3]};\n"), []),
    # the state between the vacuum solution and its flux, changed on the way: wrong, and right by a detour
    "the flux function gets 1.01 times the density": (changed("1.01f * work[0]"), []),
    "the flux function gets the density by a detour": (changed("fmaxf(work[0], 0.0f)"), []),
    "the flux function gets a copy of the state": (changed("work[0]"), []),
    "a piece leaves nothing, the entry reads it": ([(FIRST, ""), ("(rs - u[0])", "(rs - q[0])"),
                                                    (SPLIT, SPLIT + "    f[0] += 0.0f * u[0];\n")], []),
}
OVERLAP = {
    "with an input": ([(SPLIT, "    split(work, dim, work, f);\n")], []),
    "with an output": ([(SPLIT, "    split(work, dim, f, f);\n")], []),
    "with a part of an input": ([("    float u[4];\n    vacuum", "    float u[8];\n    vacuum"),
                                 (VACUUM, "    vacuum(ql, qr, dim, at, u);\n    work[0] = 0.0f;\n"),
                                 (SPLIT, "    split(u, dim, &u[2], f);\n")], []),
}

WORK, U = '"work": "scratch"', '"u": "scratch"'
FLUX = '"f": "flux"}\n  },\n  "state"'
RIGHT = '"qr": "right", "dim": "direction", "at": "position", "work"'
NO_CONST = ("face(const float ql[4], const float qr[4]", "face(const float ql[4], float qr[4]")
qr_scratch = (RIGHT, RIGHT.replace('"right"', '"scratch"'))
f_scratch = (FLUX, FLUX.replace('"flux"', '"scratch"'))
MAPPED = {
    "const input": ([], [qr_scratch]),
    "input": ([NO_CONST], [qr_scratch]),
    "input that is written": ([NO_CONST, (SAMPLE, SAMPLE + "  qr[0] = 0.0f;\n")], [qr_scratch]),
    "flux": ([], [f_scratch]),
    "flux and work exchanged": ([], [f_scratch, (WORK, '"work": "flux"')]),
    "position": ([], [('"at": "position", "work"', '"at": "scratch", "work"')]),
    "flux of a piece": ([], [('"u": "scratch", "f": "flux"', '"u": "flux", "f": "scratch"')]),
    "flux of a piece, which is wrong": ([("  f[0] = u[in];\n", "  f[0] = 1.01f * u[in];\n")],
                                        [('"u": "scratch", "f": "flux"', '"u": "flux", "f": "scratch"')]),
    "never touched": ([(VACUUM, "    float w[4];\n    vacuum(ql, qr, dim, at, w);\n"), (SPLIT, "    split(w, dim, u, f);\n")], []),
    "no role": ([], [(WORK + ",\n                  ", "")]),
    "output called an input": ([], [(U, '"u": "other"')]),
}


# scratch_arguments/struct: a struct w, and pointers to one number: ratio, and span of the estimator.
CALL = "sl, sm, sr, ratio, out);\n"
STRUCT_RIGHT = {
    "nothing changed": ([], []),
    "the entry uses what a piece left": ([(CALL, CALL + "    out->f[0] += *ratio - *ratio;\n")], []),
    "a local variable": ([(CALL, CALL.replace("ratio", "&mine")), ("  float span;\n", "  float span;\n  float mine;\n  *ratio = 1.0f;\n")], []),
}
STRUCT = {
    "number, in a piece": ([("  *ratio = 1.0f;\n", "  *ratio += 1.0f;\n")], []),
    "number, in the entry": ([("  float span;\n", "  float span;\n  out->f[0] = *ratio;\n")], []),
    "member": ([("  w->p = p;\n", "")], []),
    "member, by copy of the struct": ([("  w->p = p;\n", "  gas_state k = *w;\n  w->p = p;\n  out->f[0] = k.p;\n")], []),
    "what the estimator left": ([(CALL, CALL + "    out->f[0] += 0.0f * span;\n")], []),
    "the estimator reads it": ([("  *span = right - left;", "  right += 0.0f * *span;\n  *span = right - left;")], []),
    "a pointer parameter for the estimator": ([("&sl, &sm, &sr, &span);", "&sl, &sm, &sr, ratio);")], []),
    "a number twice": ([("&sl, &sm, &sr, &span);", "&sl, &sm, &sr, &sm);")], []),
}
