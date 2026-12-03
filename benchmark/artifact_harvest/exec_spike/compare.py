"""EXPLORATORY: rule-3 comparison of execution readings with the adjudicated records (see RULES.md, committed before
any adapter ran). Nothing here is a round-2 result.
"""
import ast
import re
from fractions import Fraction

_KIND = re.compile(r'(?<=[0-9.])_[A-Za-z]\w*$')       # Fortran kind suffix: 1.0_dp, 2_wp, ...
_DEXP = re.compile(r'(?<=[0-9.])[dD](?=[+-]?[0-9])')  # Fortran d exponent
_CSUF = re.compile(r'(?<=[0-9.])[fFlL]$')             # C / C++ float suffixes


def _strip_literal(tok):
    tok = _KIND.sub('', tok)
    tok = _DEXP.sub('e', tok)
    tok = _CSUF.sub('', tok)
    return tok


def _normalise(text):
    return re.sub(r'[0-9][0-9A-Za-z_.+]*', lambda m: _strip_literal(m.group(0)), text)


class NotComparable(Exception):
    pass


def _int_only(node):
    for n in ast.walk(node):
        if isinstance(n, ast.Constant) and not (isinstance(n.value, int) and not isinstance(n.value, bool)):
            return False
    return True


def _eval(node, exact):
    if isinstance(node, ast.Expression):
        return _eval(node.body, exact)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return Fraction(node.value) if exact else node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = _eval(node.operand, exact)
        return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.BinOp):
        a, b = _eval(node.left, exact), _eval(node.right, exact)
        if isinstance(node.op, ast.Add):
            return a + b
        if isinstance(node.op, ast.Sub):
            return a - b
        if isinstance(node.op, ast.Mult):
            return a * b
        if isinstance(node.op, ast.Div):
            if exact:
                return Fraction(a) / Fraction(b)
            return a / b                     # Python and Julia: int/int and float division give a double
        if isinstance(node.op, ast.FloorDiv):  # only produced from Julia '//' (rational constructor)
            if isinstance(a, float) or isinstance(b, float):
                raise NotComparable('// with a float operand')
            return Fraction(a) / Fraction(b)
    raise NotComparable(ast.dump(node))


def literal_value(text, language):
    """(value, exact) of a numeric literal expression; raises NotComparable otherwise."""
    t = _normalise(text.strip())
    if language != 'julia' and '//' in t:
        raise NotComparable('// outside Julia')
    try:
        node = ast.parse(t, mode='eval')
    except SyntaxError as e:
        raise NotComparable(str(e))
    exact = _int_only(node)
    return _eval(node, exact), exact


def adjudicated_value(entry, language):
    """(value, exact) of a record entry, from its factors if any, else its text (RULES.md)."""
    parts = entry.get('factors')
    if not parts:
        return literal_value(entry['text'], language)
    vals = []
    for p in parts:
        p = p.strip()
        if p == '1':
            vals.append(('*', Fraction(1), True))
        elif p.startswith('/'):
            v, ex = literal_value(p[1:], language)
            vals.append(('/', v, ex))
        else:
            v, ex = literal_value(p, language)
            vals.append(('*', v, ex))
    exact = all(ex for _, _, ex in vals)
    acc = Fraction(1) if exact else None
    for op, v, _ in vals:
        if not exact:
            v = float(v) if isinstance(v, Fraction) and v.denominator != 1 else (int(v) if isinstance(v, Fraction) else v)
        if acc is None:
            acc = (1 / v) if op == '/' else v
        elif op == '*':
            acc = acc * v
        else:
            acc = acc / v
    return acc, exact


def exec_value(d):
    """(Fraction, is_float) from a reading entry {'value': 'p/q', 'float': bool}."""
    p, q = d['value'].split('/')
    return Fraction(int(p), int(q)), bool(d['float'])


def agree(exec_entry, adj):
    """Rule 3 equality. exec_entry: reading dict or None (absent = 0); adj: (value, exact)."""
    ev, efl = exec_value(exec_entry) if exec_entry is not None else (Fraction(0), False)
    av, aexact = adj
    if efl:
        target = float(av) if isinstance(av, Fraction) else float(av)
        return Fraction(target) == ev
    return Fraction(av) == ev


def language_of(path):
    return {'.jl': 'julia', '.py': 'python'}.get(path[path.rfind('.'):], 'other')


def compare_artifact(record, reading):
    """Compare one adjudicated artifact with its execution reading in the record's form.
    Returns dict with per-position rows and counts."""
    form = record['form']
    got = reading.get(form) or {}
    lang = language_of(record['file'])
    rows, seen = [], set()
    for e in record['entries']:
        pos = e['pos']
        seen.add(pos)
        try:
            adj = adjudicated_value(e, lang)
        except NotComparable as exc:
            rows.append({'pos': pos, 'status': 'not comparable', 'text': e['text'], 'why': str(exc),
                         'line': e.get('line'), 'exec': got.get(pos)})
            continue
        ex = got.get(pos)
        ok = agree(ex, adj)
        av = adj[0]
        rows.append({'pos': pos, 'status': 'agree' if ok else 'mismatch', 'text': e['text'],
                     'factors': e.get('factors'), 'line': e.get('line'),
                     'adjudicated': {'value': '%d/%d' % Fraction(av).as_integer_ratio(), 'exact': adj[1],
                                     'float': isinstance(av, float)},
                     'exec': ex if ex is not None else {'value': '0/1', 'float': False, 'absent': True}})
    for pos, ex in sorted(got.items()):
        if pos in seen:
            continue
        if exec_value(ex)[0] != 0:
            rows.append({'pos': pos, 'status': 'execution only', 'exec': ex})
    counts = {}
    for r in rows:
        counts[r['status']] = counts.get(r['status'], 0) + 1
    return {'form': form, 'rows': rows, 'counts': counts}
