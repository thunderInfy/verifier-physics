"""EXPLORATORY: assembles results.json and agreement.md of the execution-extraction spike from the adapter outputs
in out/ (written by run_adapter.py / run_adapter.jl inside bubblewrap). Nothing here is a round-2 result.

usage: python -I build_results.py      (from the repository root; reads only committed files, no network)
"""
import glob
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from compare import compare_artifact, exec_value  # noqa: E402

AH = os.path.dirname(HERE)
LOADER = os.path.join(AH, 'round1', 'loader_S6.jsonl')
NOTE = 'EXPLORATORY: execution-extraction spike (not a round-2 result)'
REFUSAL_ROWS = ['maximal_literal_refusal', 'coverage_refusal', 'outside_input_form']
APART_ROWS = ['schema_refusal', 'incomplete']


def ext_of(path):
    return os.path.splitext(path)[1]


def lang_of(path):
    e = ext_of(path)
    return {'.py': 'Python', '.jl': 'Julia', '.f90': 'Fortran', '.h': 'C/C++', '.c': 'C/C++', '.C': 'C/C++'}.get(e, e)


def population():
    pop = {}
    for f in sorted(glob.glob(os.path.join(AH, 'extracted', '*', 'adjudicated.json'))):
        d = json.load(open(f))
        for r in d['regions']:
            for a in r.get('artifacts') or []:
                if a.get('type_T'):
                    pop[(d['repository'], a['artifact_id'])] = (d['commit'], a)
    return pop


def loader_rows():
    rows = {}
    for line in open(LOADER):
        r = json.loads(line)
        rows[(r['repository'], r['artifact_id'])] = r
    return rows


def adapter_outputs():
    outs = {}
    for f in sorted(glob.glob(os.path.join(HERE, 'out', '*.json'))):
        d = json.load(open(f))
        for a in d['artifacts']:
            outs[(d['repository'], a['artifact_id'])] = (d, a)
    return outs


def frac(s):
    p, q = s.split('/')
    return Fraction(int(p), int(q))


def control(outs, rows):
    """Rule 5: RootedTrees.jl artifacts round 1 typed, against the loader's typed items."""
    res = []
    for key, r in sorted(rows.items()):
        if r['row'] != 'typed':
            continue
        item = r['items'][0]
        entry = {'repository': key[0], 'artifact_id': key[1], 'file': r['file'], 'lines': r['lines'],
                 'mode': r['mode'], 'typed': item['raw']}
        got = outs.get(key)
        if not got or not got[1]['executable']:
            entry['result'] = 'not executable'
            entry['reason'] = got[1].get('reason') if got else 'no adapter output'
            res.append(entry)
            continue
        bu = got[1]['reading']['butcher']
        pos = []
        for i, row in enumerate(item['raw']['A']):
            for j, t in enumerate(row):
                pos.append(('A[%d][%d]' % (i + 1, j + 1), t))
        for j, t in enumerate(item['raw']['b']):
            pos.append(('b[%d]' % (j + 1), t))
        exact_eq = double_eq = 0
        diffs = []
        for p, t in pos:
            typed = Fraction(t) if '/' not in t and '.' in t else frac(t if '/' in t else t + '/1')
            ev, efl = exec_value(bu[p])
            e1 = ev == typed
            e2 = ev == Fraction(float(typed)) if efl else e1
            exact_eq += e1
            double_eq += e2
            if not e1:
                diffs.append({'pos': p, 'typed': t, 'exec': bu[p]['value'], 'exec_float': efl,
                              'exec_repr': bu[p].get('repr'), 'equal_as_double': e2})
        entry.update({'positions': len(pos), 'equal_exact': exact_eq, 'equal_as_double': double_eq,
                      'differences': diffs,
                      'result': 'reproduced exactly' if exact_eq == len(pos) else
                                ('reproduced as doubles (rule 3), not as exact rationals' if double_eq == len(pos)
                                 else 'NOT reproduced')})
        res.append(entry)
    return res


def main():
    pop = population()
    rows = loader_rows()
    outs = adapter_outputs()
    arts = []
    for key in sorted(pop):
        commit, rec = pop[key]
        lr = rows.get(key, {})
        base = {'repository': key[0], 'artifact_id': key[1], 'commit': commit, 'file': rec['file'],
                'lines': rec['lines'], 'language': lang_of(rec['file']), 'form': rec['form'],
                'step_code': rec.get('step_code'), 'inactive': rec.get('inactive'),
                'round1_row': lr.get('row'), 'round1_cause': lr.get('cause')}
        if key in outs:
            d, a = outs[key]
            base.update({'attempted': True, 'executable': a['executable'], 'method': a.get('method'),
                         'calls': a.get('calls'), 'replaced': a.get('replaced'),
                         'adapter': d['adapter'], 'adapter_sha256': d['adapter_sha256']})
            if a['executable']:
                base['reading'] = a['reading']
                if 'positions_from' in a:
                    base['positions_from'] = a['positions_from']
                if 'statements' in a:
                    base['statements'] = a['statements']
                base['agreement'] = compare_artifact(rec, a['reading'])
            else:
                base['bucket'] = a.get('bucket')
                base['reason'] = a.get('reason')
                for k in ('build', 'import_attempt'):
                    if k in a:
                        base[k] = a[k]
        elif base['language'] in ('Fortran', 'C/C++'):
            base.update({'attempted': False, 'executable': None, 'bucket': 'not attempted: Fortran/C/C++ (brief, C)',
                         'reason': 'stays on the text route'})
        elif base['language'] == 'Julia':
            base.update({'attempted': False, 'executable': None,
                         'bucket': 'not attempted: Julia repository outside the brief list',
                         'reason': 'the brief orders RootedTrees.jl, ClimaTimeSteppers.jl, XCALibre.jl only'})
        else:
            base.update({'attempted': False, 'executable': None, 'bucket': 'no adapter output', 'reason': ''})
        arts.append(base)
    res = {'note': NOTE + '; per type-T artifact of the landed adjudicated records: executable or not, method, '
                          'exact readings ("p/q"), rule-3 agreement. Rules: RULES.md',
           'population': len(arts), 'artifacts': arts, 'control': control(outs, rows)}
    s = json.dumps(res, indent=1)
    with open(os.path.join(HERE, 'results.json'), 'w') as fh:
        fh.write('{' + s[1:].lstrip() + '\n')
    with open(os.path.join(HERE, 'agreement.md'), 'w') as fh:
        fh.write(render(res))


def render(res):
    arts = res['artifacts']
    L = [NOTE + '. Rule-3 agreement with the text route, rule-5 control, rule-7 guard false-alarm table.', '',
         'Generated by `build_results.py` from `out/*.json`; rules fixed in `RULES.md` before any adapter ran.', '']
    # coverage
    by_lang = {}
    for a in arts:
        by_lang.setdefault(a['language'], []).append(a)
    L += ['## Coverage of the 74 type-T artifacts', '',
          '| language | artifacts | attempted | executed | not executable / not code |',
          '|---|---|---|---|---|']
    for lang in sorted(by_lang):
        xs = by_lang[lang]
        L.append('| %s | %d | %d | %d | %d |' % (lang, len(xs), sum(1 for a in xs if a['attempted']),
                                              sum(1 for a in xs if a['executable']),
                                              sum(1 for a in xs if a['executable'] is False)))
    L.append('| total | %d | %d | %d | %d |' % (len(arts), sum(1 for a in arts if a['attempted']),
                                              sum(1 for a in arts if a['executable']),
                                              sum(1 for a in arts if a['executable'] is False)))
    L += ['', '### Buckets (not executed)', '', '| bucket | n | artifacts |', '|---|---|---|']
    buckets = {}
    for a in arts:
        if not a['executable']:
            buckets.setdefault(a['bucket'], []).append('%s %s' % (a['repository'].split('/')[1], a['artifact_id']))
    for b in sorted(buckets):
        xs = buckets[b]
        shown = ', '.join(xs) if len(xs) <= 12 else ', '.join(xs[:12]) + ', ...'
        L.append('| %s | %d | %s |' % (b, len(xs), shown))
    # rule 3 table
    L += ['', '## Rule 3: execution vs adjudicated record, per repository', '',
          'Positions are the record\'s entries (in the record\'s form). "execution only" = nonzero execution '
          'coefficients at positions the record does not list (split: c abscissae vs other).', '',
          '| repository | artifacts executed | positions compared | agree | mismatch | not comparable | '
          'execution only (c) | execution only (other) |', '|---|---|---|---|---|---|---|---|']
    per = {}
    findings = []
    for a in arts:
        if not a['executable']:
            continue
        p = per.setdefault(a['repository'], [0, 0, 0, 0, 0, 0, 0])
        p[0] += 1
        for r in a['agreement']['rows']:
            st = r['status']
            if st == 'execution only':
                if r['pos'].startswith('c['):
                    p[5] += 1
                else:
                    p[6] += 1
                continue
            p[1] += 1
            if st == 'agree':
                p[2] += 1
            elif st == 'mismatch':
                p[3] += 1
                findings.append((a, r))
            else:
                p[4] += 1
    tot = [0] * 7
    for repo in sorted(per):
        p = per[repo]
        tot = [x + y for x, y in zip(tot, p)]
        L.append('| %s | %s |' % (repo, ' | '.join(str(x) for x in p)))
    L.append('| total | %s |' % ' | '.join(str(x) for x in tot))
    L += ['', '### Findings (mismatches)', '']
    if not findings:
        L.append('None: every compared position agrees under rule 3.')
    for a, r in findings:
        L.append('- %s %s:%s %s %s: record %r -> %s; execution %s' % (
            a['repository'], a['file'], r.get('line'), a['artifact_id'], r['pos'], r['text'],
            r['adjudicated']['value'], r['exec'].get('repr') or r['exec']['value']))
    # exec-only other
    others = [(a, r) for a in arts if a['executable'] for r in a['agreement']['rows']
              if r['status'] == 'execution only' and not r['pos'].startswith('c[')]
    if others:
        L += ['', '### Execution-only positions other than c', '']
        for a, r in others:
            L.append('- %s %s %s = %s' % (a['repository'], a['artifact_id'], r['pos'],
                                          r['exec'].get('repr') or r['exec']['value']))
    # float facts
    L += ['', '### What the code computes vs the intended fraction', '',
          'Executed values that are doubles whose exact value is not the short decimal/fraction written '
          '(reported, not rounded back):', '']
    fl = []
    for a in arts:
        if not a['executable']:
            continue
        for pos, v in sorted(a['reading'].get(a['form'], {}).items()):
            if v.get('float') and frac(v['value']).denominator not in (1, 2, 4, 8, 16, 32, 64):
                fl.append('%s %s %s = %s (exactly %s)' % (a['repository'].split('/')[1], a['artifact_id'], pos,
                                                         v.get('repr'), v['value']))
    L += ['- ' + x for x in fl] if fl else ['None.']
    # stage times from tagging
    tg = [a for a in arts if a['executable'] and a.get('method') == 'tagging']
    if tg:
        L += ['', '### Stage times read from the time argument of each right-hand-side call (tagging)', '',
              'Where a record lists c (moose) they are compared above; where it does not (pyGIMLi) they are only '
              'reported. pyGIMLi T0002.2 (order == 3) passes self.time to all three calls, so its stage times are '
              'all 0 (pygimli/solver/solver.py:2775, 2778, 2781).', '']
        for a in tg:
            cs = a['reading']['butcher']
            cc = ['%s=%s' % (k, cs[k].get('repr') or cs[k]['value']) for k in sorted(cs) if k.startswith('c[')]
            L.append('- %s %s: %s' % (a['repository'].split('/')[1], a['artifact_id'], ', '.join(cc) or 'none'))
    # control
    L += ['', '## Rule 5 control: RootedTrees.jl artifacts typed by round 1', '',
          '| artifact | file:lines | mode | result | positions | equal as exact rationals | equal as doubles |',
          '|---|---|---|---|---|---|---|']
    for c in res['control']:
        L.append('| %s | %s:%s | %s | %s | %s | %s | %s |' % (
            c['artifact_id'], c['file'], '-'.join(str(x) for x in c['lines']), c['mode'], c['result'],
            c.get('positions', ''), c.get('equal_exact', ''), c.get('equal_as_double', '')))
    for c in res['control']:
        for dd in c.get('differences', []):
            L.append('- %s %s: round 1 typed %s; the code computes %s (%s)' % (
                c['artifact_id'], dd['pos'], dd['typed'], dd['exec_repr'] or dd['exec'], dd['exec']))
        if c['result'] == 'not executable':
            L.append('- %s: not executable: %s' % (c['artifact_id'], c['reason']))
    # rule 7
    L += ['', '## Rule 7: what round 1 did with each executed artifact (exploratory, small n, not random)', '',
          'Only artifacts whose code could run are here, so the subset is selected by executability, not at '
          'random. A false alarm means the record\'s values all agree with execution; the guard may still have been '
          'right to be cautious.', '',
          '| round-1 row | cause | n extracted | n false alarm (values) | n real mismatch |', '|---|---|---|---|---|']
    tab = {}
    for a in arts:
        if not a['executable']:
            continue
        k = (a['round1_row'], a['round1_cause'])
        t = tab.setdefault(k, [0, 0, 0, []])
        t[0] += 1
        mism = [r for r in a['agreement']['rows'] if r['status'] == 'mismatch']
        if mism:
            t[2] += 1
        else:
            t[1] += 1
        t[3].append(a['repository'].split('/')[1] + ' ' + a['artifact_id'])
    order = REFUSAL_ROWS + APART_ROWS + ['typed']
    for k in sorted(tab, key=lambda k: (order.index(k[0]) if k[0] in order else 99, str(k[1]))):
        t = tab[k]
        fa = t[1] if k[0] != 'typed' else '(typed)'
        L.append('| %s | %s | %d | %s | %d |' % (k[0], k[1], t[0], fa, t[2]))
    L += ['', 'schema_refusal and incomplete rows are listed apart from the lexical/coverage refusals (brief, rule 7).',
          '', 'Artifacts per row:', '']
    for k in sorted(tab, key=lambda k: (order.index(k[0]) if k[0] in order else 99, str(k[1]))):
        L.append('- %s / %s: %s' % (k[0], k[1], ', '.join(tab[k][3])))
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    main()
