"""The numbers that a decimal literal of the C files may stand for, and what the record says of such literals: PROPERTIES.md,
"Decimals that are gamma as a machine number". The comparison itself is `CFile._compare` of creader.py."""
from fractions import Fraction as Q


def known(g):
    """((name, number), ...) in the order of the rule. The first number that is stored as the literal is taken."""
    g = Q(g)
    return (("g", g), ("g-1", g - 1), ("g+1", g + 1), ("(g-1)/2", (g - 1) / 2), ("(g+1)/2", (g + 1) / 2), ("1/g", 1 / g),
            ("1/(g-1)", 1 / (g - 1)), ("1/(g+1)", 1 / (g + 1)), ("2/(g-1)", 2 / (g - 1)), ("2/(g+1)", 2 / (g + 1)),
            ("(g-1)/(g+1)", (g - 1) / (g + 1)), ("(g-1)/(2g)", (g - 1) / (2 * g)), ("(g+1)/(2g)", (g + 1) / (2 * g)),
            ("2g/(g-1)", 2 * g / (g - 1)), ("2g/(g+1)", 2 * g / (g + 1)), ("g/(g-1)", g / (g - 1)))


def read_as(row):
    """One literal in words."""
    if "is not" in row:
        name, e = row["is not"].split(" = ")
        return (f"{row['literal']} is not {short(e)} ({name}) as a {row['type']}: it is read as this decimal, and the code has another number "
                "than the textbook")
    more = f" (so {'is' if len(row['also stored as it']) == 1 else 'are'} {', '.join(row['also stored as it'])})" if "also stored as it" in row else ""
    return f"{row['literal']} read as {short(row['read as'])} ({row['which is']}), the same {row['type']}{more}"


def short(e):
    return e if len(e) < 16 else f"{float(Q(e)):.17g}..."


def note(rows):
    """[what a verdict says], or []. One note for all literals of the direction that are read as another number."""
    some = [read_as(x) for x in rows if "which is" in x]
    return ["; ".join(some)] if some else []


def shown(rows):
    """The lines of the summary."""
    return [f"CONSTANT: {read_as(x)}; used at {', '.join(x['used at'])}" for x in rows]
