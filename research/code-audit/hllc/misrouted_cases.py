"""Our own solvers with a changed vacuum test, for the tests of `misrouted.py`. Three styles: states by pointer to a struct (5/3), plain
numbers by value (7/5), arrays (5/3). A case is (style, edits of the C file); an edit is (old, new), old exactly once in the file."""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = {"struct": ("examples/struct", "face.c"), "plain": ("examples/plain", "flux.c"), "array": ("scratch_arguments", "solver.c")}
TEST = {"struct": "qr->u[dim] - ql->u[dim] >= 2.0f * (al + ar) / (GAMMA - 1.0f)",
        "plain": "2.0f / (gam - 1.0f) * (al + ar) > ur - ul",                                # says that no vacuum forms
        "array": "qr[1 + dim] - ql[1 + dim] >= 2.0f * (al + ar) / (GAMMA - 1.0f)"}


def write(folder, style, edits):
    """The solver in a new folder; its mapping file."""
    where, name = FILES[style]
    shutil.copytree(os.path.join(HERE, where), folder)
    with open(os.path.join(folder, name)) as f:
        text = f.read()
    for old, new in edits:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    with open(os.path.join(folder, name), "w") as f:
        f.write(text)
    return os.path.join(folder, "map.json")


def test(style, condition):
    """The vacuum test `condition`, written with du, ul, ur, al, ar, K = 2/(g-1) and G = g - 1, as in the style."""
    words = {"struct": ("qr->u[dim]", "ql->u[dim]", "GAMMA"), "plain": ("ur", "ul", "gam"), "array": ("qr[1 + dim]", "ql[1 + dim]", "GAMMA")}[style]
    out, word = "", ""
    table = {"ur": words[0], "ul": words[1], "du": f"({words[0]} - {words[1]})", "K": f"(2.0f / ({words[2]} - 1.0f))",
             "G": f"({words[2]} - 1.0f)", "g": words[2]}
    for c in condition + " ":
        if c.isalnum() or c in "_.":
            word += c
        else:
            out += table.get(word, word) + c
            word = ""
    out = out.strip()
    return style, [(TEST[style], f"!({out})" if style == "plain" else out)]


BRACKETS = {f"{style}, {name}": test(style, text) for style in FILES for name, text in (
    ("2/(g-1) only on aL", "du >= K * al + ar"), ("2/(g-1) only on aR", "du >= al + K * ar"))}
LOW = {f"{style}, 10% too low": test(style, "du >= 0.9f * K * (al + ar)") for style in FILES}
HIGH = {f"{style}, {name}": test(style, text) for style in FILES for name, text in (
    ("twice too high", "du >= 2.0f * K * (al + ar)"), ("10% too high", "du >= 1.1f * K * (al + ar)"))}
NEVER = {style: test(style, "du >= 1.0e30f + K * (al + ar)") for style in FILES}
EXCHANGED = {style: test(style, "ul - ur >= K * (al + ar)") for style in FILES}
STRICT = {style: test(style, "du > K * (al + ar)") for style in FILES}

FORMS = {"du >= 2 (aL + aR) / (g-1)": "du >= 2.0f * (al + ar) / G", "(g-1) du >= 2 (aL + aR)": "G * du >= 2.0f * (al + ar)",
         "the two edges": "ul + 2.0f * al / G <= ur - 2.0f * ar / G", "the difference": "du - K * (al + ar) >= 0.0f"}
RIGHT = {f"{style}, {name}": test(style, text) for style in FILES for name, text in FORMS.items()}

CONSTANTS = {"struct": ("0.6666667f", "0.66666666f", "0.6666666f"), "plain": ("0.40000004f", "0.39999998f")}
TIMES = {"struct": ("3.0000002f", "2.9999998f"), "plain": ("5.0000005f", "4.9999995f")}
ROUNDED = {f"{style}, {name}, {c}": test(style, text.replace("G", c)) for style in CONSTANTS for c in CONSTANTS[style]
           for name, text in FORMS.items() if "K" not in text}
ROUNDED |= {f"{style}, {name}, {c}": test(style, text.replace("K", c)) for style in TIMES for c in TIMES[style]
            for name, text in (("du >= k (aL + aR)", "du >= K * (al + ar)"), ("the difference", FORMS["the difference"]))}

# A test 10% too low, but the vacuum branch looks again and gives the HLLC flux, with speeds of its own text, if no vacuum forms.
CALL = "    vacuum(ql, qr, dim, at, out);\n"
AGAIN = """    float al = sqrtf(GAMMA * ql->p / ql->rho);
    float ar = sqrtf(GAMMA * qr->p / qr->rho);
    if (qr->u[dim] - ql->u[dim] >= 2.0f * (al + ar) / (GAMMA - 1.0f)) {
      vacuum(ql, qr, dim, at, out);
    } else {
      float ml;
      float mr;
      sl = fminf(ql->u[dim] - al, qr->u[dim] - ar);
      sr = fmaxf(ql->u[dim] + al, qr->u[dim] + ar);
      ml = ql->rho * (sl - ql->u[dim]);
      mr = qr->rho * (sr - qr->u[dim]);
      sm = (qr->p - ql->p + ml * ql->u[dim] - mr * qr->u[dim]) / (ml - mr);
      sample(ql, qr, dim, at, sl, sm, sr, out);
    }
"""
HARMLESS = "struct", [*test("struct", "du >= 0.9f * K * (al + ar)")[1], (CALL, AGAIN)]

# The left fan is also taken where the two edges have crossed, which no state with vacuum does: dead code behind a right test. Behind a
# test without its factor 2, a state without vacuum and with uL < -3 aL gets there, and a / al is negative.
FAN = "} else if (ul + 2.0f * al / (GAMMA - 1.0f) > at) {"
CROSSED = [(FAN, FAN[:-3] + """
             || ul + 2.0f * al / (GAMMA - 1.0f) > ur - 2.0f * ar / (GAMMA - 1.0f) + 0.25f * (al + ar)) {""")]
NEGATIVE_BASE = "struct", [*test("struct", "du >= 0.5f * K * (al + ar)")[1], *CROSSED]
NEGATIVE_BASE_RIGHT = "struct", CROSSED

# With SL = uL - aL and SR = uR + aR, S* <= SL exactly if rR aR (uR - uL + aL - aR/g) + (1 + g) pL <= 0. The test sends just these
# states to the vacuum branch too, so every state on the wrong route is outside G.
OUTSIDE = [(TEST["struct"], TEST["struct"] + "\n      || qr->rho * ar * (qr->u[dim] - ql->u[dim] + al - ar / GAMMA) + (1.0f + GAMMA) * ql->p <= 0.0f")]
ONE_SIDED = [("fminf(ql->u[dim] - al, qr->u[dim] - ar)", "ql->u[dim] - al"), ("fmaxf(ql->u[dim] + al, qr->u[dim] + ar)", "qr->u[dim] + ar")]


def outside(folder):
    path = write(folder, "struct", OUTSIDE)
    with open(os.path.join(folder, "estimate.c")) as f:
        text = f.read()
    for old, new in ONE_SIDED:
        assert text.count(old) == 1
        text = text.replace(old, new)
    with open(os.path.join(folder, "estimate.c"), "w") as f:
        f.write(text)
    return path
