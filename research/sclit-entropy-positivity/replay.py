#!/usr/bin/env -S python3 -B -S
"""Offline replay of the archived entropy and positivity comparisons."""
import argparse
import json
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
from types import ModuleType

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / 'benchmark/differential'
RERUN = BASE / 'rerun_20261212T170849Z'
SEED = 20261201
PINS = {
    'ENCODING.md': '6c8af13bdfbe7ad053241ba1ed09e4665251d7769c5d11a2634dc6a9b26ed21b',
    'gen.py': '80607081556b7f3bffee6d3bf380e2dd129d0fb3aa6245d2fcf55278ebddb0da',
    'results_full.json': 'b479b6d0bde0ad4cae40934d86c523a3c89ecab901e523e9e1ea2fb201fcf0e3',
    'checker_full.jsonl': 'c21d6e8b85a20efc98ae1779bc7e4b4f880ccf185b0823189760cf1b5e9f7aac',
    'solvers_full.jsonl': 'ad23a8cfaa9b538b7f96ad2667d89e23dd5e2ac0d7b1133e387899917a4fd980',
    'PROVENANCE.md': '657a28f61cfa11af9f454badc6047e7069105ae35c4850dc36ab13401887303e',
    'check_cases.py': '5c2f68d233fc1381d2f092cb7caea087e0770982115f55cc85f080a412093782',
    'projection': '24356a51fcefe58ead56db9850c72a33f5070608b91976e4d440496f9dc0cf22',
    'results': '06d5fdb83bebea7ba1da51b63efc3aaeef9711da53d4f4b428bff527f774176b',
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verified(name, data):
    require(sha256(data).hexdigest() == PINS[name], f'SHA-256 mismatch for {name}')
    return data


def read(path):
    return verified(path.name, path.read_bytes())


def module(path):
    mod = ModuleType(path.stem)
    exec(compile(read(path), path.name, 'exec'), vars(mod))
    return mod


def index(rows, expected=None):
    out = {}
    for row in rows:
        key = row['id']
        require(key not in out, f'duplicate ID {key}')
        out[key] = row
    if expected is not None:
        require(out.keys() == expected.keys(), 'ID set mismatch')
    return out


def reconstruct(row):
    field, formula = row['scheme'].split(': ', 1)
    key, _, value = row['claim'].partition(' ')
    claims = {} if row['claim'] == 'none' else {key: json.loads(value)}
    return dict(pde=dict(flux=row['pde_flux']), params=row['params'],
                scheme={field: formula}, claims=claims)


def project(archive, generated):
    require(len(archive) == 516 and Counter(r['purpose'] for r in archive.values())
            == {'compare': 486, 'well_formed': 30}, 'archive population changed')
    comparisons = Counter()
    inputs = []
    for key, row in archive.items():
        spec = reconstruct(row)
        source = generated[key]
        require(spec == source['spec'] and all(row[k] == source[k] for k in
                ('kind', 'variant', 'purpose')), f'generator mismatch {key}')
        if row['purpose'] == 'compare':
            comparisons[row['comparison']] += 1
            if row['comparison'] != 'agreement' and row['kind'] != 'tvd_under_cfl':
                inputs.append(dict(id=key, spec=spec))
    require(comparisons == {'agreement': 428, 'not compared': 57,
                            'consistent (weaker sentence)': 1} and len(inputs) == 20,
            'comparison split changed')
    verified('projection', (json.dumps(inputs, indent=2) + '\n').encode())
    return inputs


def check_history(row, checker, solvers):
    key = row['id']
    require(all(row[k] == checker[k] for k in ('kind', 'purpose', 'variant'))
            and row['checker'] == checker['original'] == checker['orig']['verdict']
            and row['comparison'] == solvers['comparison_original']
            and row['relation'] == solvers['relation']
            and row['outcome'] == solvers['outcome']
            and row['well_formed']['well_formed'] == solvers['well_formed'],
            f'history mismatch {key}')
    require(sha256(row['sentence'].encode()).hexdigest() == solvers['sentence_sha256'],
            f'sentence mismatch {key}')


# Use only the pinned checker's expression and rational polynomial arithmetic here.
exact = module(HERE / 'check_cases.py')


def polynomial(text, params):
    return exact.substitute(exact.parse(text, params), {'u': exact.X}, True)


def evaluate(spec, witness):
    p = {k: exact.rational(v) for k, v in spec['params'].items()}
    f = polynomial(spec['pde']['flux'], p)
    F = exact.parse(spec['scheme']['numerical_flux'], p, True)
    m = {k: exact.rational(v) for k, v in witness.items()}
    step, w = m['lam'], m['w']
    claims = spec['claims']
    if 'positive_cfl' in claims:
        left, center, right = m['um1'], m['u0'], m['up1']
        lo, hi = map(exact.rational, claims['positive_cfl'])
        a = f.at(1) - f.at(0)
        require(lo <= m['nu'] == a*step <= hi and min(left, center, right) >= 0,
                'outside positivity domain')
        # point evaluates original divisions even when their numerator vanishes.
        incoming = exact.point(F, left, center, step)
        outgoing = exact.point(F, center, right, step)
        update = center - step*(outgoing-incoming)
        require(f == exact.const(a)*exact.X, 'expected linear physical flux')
        return dict(model=m, a=a, bounds=[lo, hi], f_w=f.at(w), a_w=a*w,
                    F_left=incoming, F_right=outgoing, update=update,
                    violated=['positivity'] if update < 0 else [])

    claim = claims['entropy_stability']
    L, R = m['uL'], m['uR']
    c = exact.rational(claim['cfl']) if 'cfl' in claim else None
    bound = step*max(abs(L), abs(R))
    require(step > 0 and (c is None or bound <= c), 'outside entropy domain')
    v = polynomial(claim['eta'], p).derivative()
    q = polynomial(claim['q'], p)
    dd, dq, df = v.derivative().at(w), q.derivative().at(w), f.derivative().at(w)
    value = exact.point(F, L, R, step)
    dv = v.at(R) - v.at(L)
    psi = v*f - q
    diff = psi.at(R) - psi.at(L)
    residual = diff - dv*value
    tests = dict(convexity=dd >= 0, compatibility=dq == v.at(w)*df, jump=residual >= 0)
    return dict(model=m, cfl=c, step_max=bound, eta_second=dd, q_prime=dq,
                eta_prime=v.at(w), f_prime=df, product=v.at(w)*df, F=value,
                delta_v=dv, delta_psi=diff, residual=residual,
                violated=[name for name, ok in tests.items() if not ok])


def sat_model(spec, witness):
    evidence = evaluate(spec, witness)
    require(evidence['violated'], 'model does not violate the sentence')
    return evidence


def sectors(spec, result):
    """Match the printed certificates to all eight homogeneous quintics."""
    p = {k: exact.rational(v) for k, v in spec['params'].items()}
    F = exact.parse(spec['scheme']['numerical_flux'], p, True)
    claim = spec['claims']['entropy_stability']
    v = polynomial(claim['eta'], p).derivative()
    psi = v*polynomial(spec['pde']['flux'], p) - polynomial(claim['q'], p)
    x, large, inverse = exact.X, exact.X + exact.Y, exact.H
    if 'cfl' in claim:
        inverse += large * exact.const(1 / exact.rational(claim['cfl']))
    regions = {}
    for A, B in ((x, large), (large, x)):
        for L, R in product((A, -A), (B, -B)):
            flux = exact.substitute(F, dict(uL=L, uR=R, inverse=inverse), True)
            residual = psi.at(R)-psi.at(L)-(v.at(R)-v.at(L))*flux
            require(residual and all(sum(m) == 5 and a > 0 for m, a in residual.items()),
                    'unexpected degree or coefficient')
            regions[f'{L.show()}, {R.show()}'] = residual.show()
    require(len(regions) == 8 and regions == result['residual_by_L_R']
            and inverse.show() == result['inverse_lam'], 'sector certificate mismatch')


def compare(row, spec, result, checker, solvers):
    key = row['id']
    outcome, verdict, comparison = {
        'holds': ('holds', 'VERIFIED', 'agreement'),
        'fails': ('fails', 'REFUTED', 'agreement'),
        'invalid_pair': ('fails', 'MALFORMED', 'not compared'),
    }[result['status']]
    require(row['relation'] == 'equivalent' and row['checker'] == 'UNKNOWN'
            and row['comparison'] == 'not compared' and row['outcome'] == outcome
            and checker['head']['verdict'] == verdict and solvers['comparison_head'] == comparison
            and solvers['well_formed'] == 'yes', f'verdict mismatch {key}')
    if outcome == 'holds':
        sectors(spec, result)
    member = evaluate(spec, row['well_formed']['witness'])
    models = {}
    for source in (row, solvers):
        require(set(source['solvers']) == {'z3', 'cvc5'}, f'solver set mismatch {key}')
        for name in ('z3', 'cvc5'):
            report = source['solvers'][name]
            require(report['outcome'] == outcome, f'{name} mismatch {key}')
            if source is row and outcome == 'fails':
                models[name] = sat_model(spec, report['witness'])
            else:
                require(report.get('witness') is None, f'unexpected model {key}')

    def labels(source):
        return {k: v['outcome'] for k, v in source['solvers'].items()}

    return dict(id=key, relation=row['relation'], sentence_sha256=solvers['sentence_sha256'],
                original=dict(checker=row['checker'], outcome=row['outcome'],
                              comparison=row['comparison'], solvers=labels(row)),
                rerun=dict(orig=checker['orig']['verdict'], head=checker['head']['verdict'],
                           outcome=solvers['outcome'], comparison_original=solvers['comparison_original'],
                           comparison_head=solvers['comparison_head'], solvers=labels(solvers)),
                evidence=result, domain_member=member, models=models)


def replay():
    read(HERE / 'PROVENANCE.md')
    read(BASE / 'ENCODING.md')
    data = json.loads(read(BASE / 'results_full.json'))
    generator = module(BASE / 'gen.py')
    require(generator.SEED == data['seed'] == SEED, 'seed mismatch')
    archive = index(data['cases'])
    inputs = project(archive, index(generator.cases(SEED), archive))
    results = [exact.record(item) for item in inputs]
    verified('results', (json.dumps(results, indent=2, default=str) + '\n').encode())
    answers = index(results, index(inputs))

    def rerun(name):
        return index(map(json.loads, read(RERUN / name).splitlines()), archive)

    checkers, solvers = rerun('checker_full.jsonl'), rerun('solvers_full.jsonl')
    for key, row in archive.items():
        check_history(row, checkers[key], solvers[key])
    report = []
    for item in inputs:
        key = item['id']
        report.append(compare(archive[key], item['spec'], answers[key], checkers[key], solvers[key]))
    require(Counter(r['status'] for r in results) == {'holds': 7, 'fails': 4, 'invalid_pair': 9}
            and sum(len(r['models']) for r in report) == 26, 'unexpected evidence counts')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true', help='include all exact evidence')
    if parser.parse_args().json:
        print(json.dumps(replay(), indent=2, default=str))
    else:
        rows = replay()
        print('ID                         exact         original  rerun      solvers (both runs)  local violations (z3 / cvc5)')
        for r in rows:
            violations = ' / '.join('+'.join(m['violated']) for m in r['models'].values())
            print(f"{r['id']:26} {r['evidence']['status']:13} {r['original']['checker']:9} "
                  f"{r['rerun']['head']:10} {r['original']['outcome']:19} {violations or '-'}")
        print('20 equivalent sentences, 7 holds (56 sectors), 4 failures, 9 invalid pairs, 26 SAT models')
