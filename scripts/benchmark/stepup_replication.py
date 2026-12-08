"""StepUp megastudy with the original authors' specification (GAPS.md item 10).
uv run --with numpy python -I scripts/stepup_replication.py -> stepup_replication.json

Milkman et al. 2021 regress weekly gym visits on arm x program-period indicators with person fixed effects and
cohort-by-week fixed effects, using weeks -52 to 4, standard errors clustered by person. With every person observed in
every week this equals: each person's change (mean of weeks 1-4 minus mean of the weeks before), regressed on arm
indicators with cohort fixed effects, robust standard errors. Computed that way here, from the raw file, for the
52-week baseline (the paper's) and the 8-week baseline (what T6 uses). Arm = the arm as randomized (intended).
This does NOT reproduce the authors' coefficients (correlation about 0.5), so the authors' own table, shipped in their
archive, is read here too and is what the repo reports as the trial's result; ours is kept beside it as a check that failed."""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import collections, csv, io, json, os, sys, zipfile
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')

def load():
    z = zipfile.ZipFile(os.path.join(R, 'raw', 'stepup_gym', 'Data_April21.zip'))
    rd = csv.reader(io.TextIOWrapper(z.open('Data/StepUp Data/pptdata.csv'), encoding='utf-8', newline='')); h = next(rd)
    c = {k: h.index(k) for k in ('participant_id', 'week', 'visits', 'cohort', 'exp_condition', 'intended_exp_condition')}
    P = {}
    for r in rd:
        p = P.setdefault(r[c['participant_id']], {'cohort': r[c['cohort']], 'arm': r[c['intended_exp_condition']] or r[c['exp_condition']], 'w': {}})
        p['w'][int(r[c['week']])] = float(r[c['visits']])
    return list(P.values())

def fit(P, base):
    rows = []
    for p in P:
        pre = [v for w, v in p['w'].items() if -base <= w <= -1]; post = [v for w, v in p['w'].items() if 1 <= w <= 4]
        if pre and post: rows.append((p['cohort'], p['arm'], np.mean(post) - np.mean(pre), np.mean(pre), len(pre), len(post)))
    arms = sorted({r[1] for r in rows} - {'Placebo Control'}); ai = {a: i for i, a in enumerate(arms)}
    y = np.array([r[2] for r in rows]); X = np.zeros((len(rows), len(arms)))
    for i, r in enumerate(rows):
        if r[1] in ai: X[i, ai[r[1]]] = 1
    coh = np.array([r[0] for r in rows])
    for g in np.unique(coh):                                   # cohort fixed effects: demean within cohort
        m = coh == g; y[m] -= y[m].mean(); X[m] -= X[m].mean(axis=0)
    bread = np.linalg.inv(X.T @ X); b = bread @ (X.T @ y); e = y - X @ b
    n, k = len(y), len(arms) + len(np.unique(coh)); V = bread @ ((X * (e ** 2)[:, None]).T @ X) @ bread * n / (n - k); se = np.sqrt(np.diag(V))
    ctl = np.mean([np.mean([v for w, v in p['w'].items() if 1 <= w <= 4]) for p in P if p['arm'] == 'Placebo Control'])
    out = [{'arm': a, 'effect': round(float(b[i]), 3), 'ci95': [round(float(b[i] - 1.96 * se[i]), 3), round(float(b[i] + 1.96 * se[i]), 3)],
            'people': int(sum(r[1] == a for r in rows))} for a, i in ai.items()]
    bal = collections.Counter((r[4], r[5]) for r in rows).most_common(3)
    return {'baseline_weeks': base, 'people': n, 'placebo_mean_visits_program_weeks': round(float(ctl), 3), 'weeks_per_person_most_common': bal,
            'arms_above_zero': sum(o['ci95'][0] > 0 for o in out), 'arms': sorted(out, key=lambda o: -o['effect'])}

def authors():
    """The coefficient table the authors ship in their archive (Regression Output/main_coef.csv): their estimate, standard error, p and rank per arm."""
    z = zipfile.ZipFile(os.path.join(R, 'raw', 'stepup_gym', 'Data_April21.zip'))
    rows = list(csv.reader(io.TextIOWrapper(z.open('Data/Regression Output/main_coef.csv'), encoding='utf-8', newline='')))[1:]
    return [{'arm': r[1], 'effect': float(r[3]), 'se': float(r[4]), 'ci95': [round(float(r[3]) - 1.96 * float(r[4]), 3), round(float(r[3]) + 1.96 * float(r[4]), 3)], 'p': float(r[5]), 'rank': int(r[6])}
            for r in rows if r[1] != 'Placebo Control']

if __name__ == '__main__':
    P = load(); out = {str(b): fit(P, b) for b in (52, 8)}; A = authors(); out['authors'] = A
    for b in ('52', '8'):
        mine = {a['arm']: a['effect'] for a in out[b]['arms']}; k = [a for a in A if a['arm'] in mine]
        out[b]['correlation_with_authors'] = round(float(np.corrcoef([mine[a['arm']] for a in k], [a['effect'] for a in k])[0, 1]), 3)
        print(b, 'correlation with the authors\' coefficients:', out[b]['correlation_with_authors'])
    out['authors_summary'] = {'arms': len(A), 'p_below_05': sum(a['p'] < .05 for a in A), 'mean_effect': round(float(np.mean([a['effect'] for a in A])), 3), 'largest': max(a['effect'] for a in A)}
    print(out['authors_summary'])
    json.dump(out, open(os.path.join(R, 'results/stepup_replication.json'), 'w'), indent=1)
    for b, o in out.items():
        print(b, 'week baseline:', o['people'], 'people; placebo mean', o['placebo_mean_visits_program_weeks'], '; arms above zero', o['arms_above_zero'], 'of', len(o['arms']), o['weeks_per_person_most_common'])
        for a in o['arms'][:6] + o['arms'][-2:]: print('  ', a['arm'][:60], a['effect'], a['ci95'], a['people'])
        print('   rank of bonus-for-returning:', [(i + 1, a['arm'][-1], a['effect']) for i, a in enumerate(o['arms']) if 'Returning' in a['arm']])
