"""T6 What works: effects of randomized moves (arms) on behavior, per trial.
uv run --with numpy python -I scripts/t6.py -> T6.md, t6.json

Two designs:
- between people (an RCT: each person gets one arm): arm mean minus control mean of a per-person outcome;
  95% interval by resampling people within each arm; d = difference / pooled SD.
- within people (micro-randomized: each person gets arms at many decision points): the weighted, centered least-squares
  estimator of Boruvka et al. 2018 (JASA 113:1112). Outcome regressed on the move indicator centered at a fixed probability,
  each decision point weighted by fixed / actual randomization probability, only decision points where the person was
  available, standard errors robust to clustering by person (CR1, t interval with people - parameters degrees of freedom).
Datasets whose events are not on this machine keep their earlier rows from t6.json, marked "earlier method".
Each trial's outcome is defined once below (SPECS), from that trial's own primary measure where the data has it.
Effects are shown as the outcome's own units and as a share of the control mean. Not adjusted for multiple arms:
in a trial with many arms, read the count of arms whose interval leaves out 0, not the single best arm.
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import bisect, collections, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import derive as dv
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
rng = np.random.default_rng(0)

def r3(x): return None if x is None else round(float(x), 3)

class U:
    """One unit's events, indexed for outcome lookups."""
    def __init__(self, ev):
        self.ev = ev; self.beh = collections.defaultdict(list)
        for e in ev:
            if e['kind'] == 'behavior' and e['t'] is not None and isinstance(e.get('value'), (int, float)) and not isinstance(e.get('value'), bool):
                self.beh[(e['behavior'], e.get('window'))].append((e['t'], e['value']))
        for v in self.beh.values(): v.sort()
        self.rows = {(e['behavior'], e.get('window'), e['t']): e for e in ev if e['kind'] == 'behavior' and e['t'] is not None}
    def mean(self, b, w, t0, t1):
        v = [x for t, x in self.beh.get((b, w), []) if t0 <= t < t1]
        return sum(v) / len(v) if v else None
    def at(self, b, w, t):
        for tt, x in self.beh.get((b, w), []):
            if abs(tt - t) < 1e-6: return x
    def day(self, b, w, d):
        v = [x for t, x in self.beh.get((b, w), []) if int(t) == d]
        return sum(v) if v else None
    def next(self, b, w, t):
        s = self.beh.get((b, w), []); i = bisect.bisect_right([tt for tt, _ in s], t + 1e-9)
        return s[i][1] if i < len(s) else None

def diff(a, b): return None if a is None or b is None else a - b

def first_report_after(u, t):
    for e in u.ev:
        if e['kind'] == 'report' and e['t'] is not None and e['t'] > t: return float(e['answered'])

# dataset: design, control arm, which prompts count, outcome(unit, prompt) -> number, outcome name, source
SPECS = {
    'stepup_gym': dict(design='between', control='Placebo Control', strata='cohort', itt='intended_arm',  # randomized within cohort, unequal shares; arm as randomized
                       caveat='These rows are the original authors\' own coefficients, read from the table in their data archive (24 of 53 arms at p < .05, as in the paper). '
                              'Our own re-analysis did not reproduce them: with person-level change from a 52-week baseline and cohort fixed effects the correlation with their coefficients is 0.52 '
                              '(0.40 with the 8-week baseline), and their top arm, a bonus for returning after a missed workout, ranks 14th in ours. Both sets are in stepup_replication.json. '
                              'Until the difference is explained, treat our megastudy estimates as wrong and theirs as the result.',
                       outcome=lambda u, p: diff(u.mean('physical_activity.gym_visits', 'week', p['t'], p['t'] + 28), u.mean('physical_activity.gym_visits', 'week', -1e9, p['t'])),
                       name='gym visits per week, 4 program weeks minus the 8 weeks before', paper='Milkman et al. 2021, Nature 600:478 (StepUp megastudy)'),
    'gym_team': dict(design='between', control='control', arms={'individual incentive', 'team of two', 'team of three', 'community group'},
                     outcome=lambda u, p: u.mean('physical_activity.gym_visits', 'week', 21, 42), name='gym visits per week, 3 incentive weeks',
                     also=('after: weeks 4-6', lambda u, p: u.mean('physical_activity.gym_visits', 'week', 42, 63))),
    'college_goals': dict(design='between', control='control', outcome=lambda u, p: u.mean('study.course_grade_points', 'course', -1e9, 1e9),
                          by=lambda p: 'performance goals' if p['experiment'].startswith('PBG') else 'task goals',  # two separate experiments: never pooled
                          strata='experiment',  # randomized within semester
                          also=('practice exams completed (of 15; task-goal experiment only)', lambda u, p: sum(x for _, x in u.beh.get(('study.practice_exams', 'before the exam'), [])) if p['experiment'].startswith('TBG') else None),
                          name='course grade points', paper='Clark, Gill, Prowse & Rush 2020, REStat'),
    'savings_trial': dict(design='between', control='control', outcome=lambda u, p: u.mean('finance.spending', 'day', p['t'], 1e9),
                          name='daily spending after the start (lower = spent less)'),
    'habitwalk': dict(design='within', factorial=True, outcome=lambda u, p: u.day('physical_activity.brisk_walk_minutes', 'day', int(p['t'])),
                      name='brisk walking minutes that day'),
    'planning_studying': dict(design='within', control='none', caveat='Only days 1 to 19, where the prompt was randomized with probability 0.5. Day 0 (everyone prompted) and days 21 to 40 (a per-child probability that is not in the data) are left out.', outcome=lambda u, p: u.day('study.vocab_app_day', 'day', int(p['t']) + 1),
                              name='used the vocabulary app the next day (0/1)'),
    'procrastination_diaries': dict(design='within', control='none', caveat='Randomization probabilities are not in the data; a constant one is assumed.', outcome=lambda u, p: u.day('study.time', 'day', int(p['t'])),
                                    name='study time that day'),
    'heartsteps': dict(design='within', control='none', binary=True,
                       outcome=lambda u, p: (lambda e: None if e is None else float(np.log(e['value'] + 0.5)))(u.rows.get(('physical_activity.walk_after_prompt', '30 min after the decision point', p['t']))),
                       covar=lambda u, p: (lambda e: None if e is None or e.get('before') is None else float(np.log(e['before'] + 0.5)))(u.rows.get(('physical_activity.walk_after_prompt', '30 min after the decision point', p['t']))),
                       name='log steps in the 30 minutes after the decision point (0.1 = about 10% more steps)', paper='Klasnja et al. 2019, Ann Behav Med 53:573 (reports 0.13, p = .06)',
                       caveat='Prompt rows exist only for decision points where the person was available. Adjusted for log steps in the 30 minutes before, as in the paper.'),
    'steph_coach': dict(design='within', control='nothing', arms={'sdec', 'sinc', 'dec', 'inc'},
                        caveat='The 7-day outcome windows of one person overlap; the person-clustered standard errors allow for that.',
                        outcome=lambda u, p: u.mean('physical_activity.steps', 'day', int(p['t']), int(p['t']) + 7), name='mean daily steps, the next 7 days'),
    'sam_smoking': dict(design='within', control='none', need_p=True,
                        caveat='Only sessions 1 and 2, where the persuasion type was drawn at random (1 in 5 each). In sessions 3 to 5 it was chosen by a policy from the person\'s state, so those are left out.', outcome=lambda u, p: u.next('smoking_cessation.prep_activity_effort', 'since the previous session', p['t']),
                        name='effort on the preparation activity, next session'),
    'drink_less_mrt': dict(design='within', control='none', outcome=lambda u, p: u.at('app_engagement.open', 'app opened 8-9pm', p['t']),
                           name='app opened in the hour after 8pm (0/1)'),
    'staywell_mrt': dict(design='within', control='none', caveat='Only decision points where the message type and no message were both possible with a recorded probability. Outcome is missing when people stop answering, which this does not correct.', outcome=lambda u, p: first_report_after(u, p['t']), name='answered the next mood question (0/1)'),
}

def ci(diffs_fn, groups, B):
    v = [diffs_fn([g[rng.integers(0, len(g), len(g))] for g in groups]) for _ in range(B)]
    v = [x for x in v if x is not None and not np.isnan(x)]
    return [r3(np.percentile(v, 2.5)), r3(np.percentile(v, 97.5))] if v else None

def strat_diff(v, c):
    """Arm minus control, compared within strata (randomization blocks) and weighted by the arm's people per stratum."""
    if v.dtype.names is None: return v.mean() - c.mean()
    cm = {}
    for s_ in np.unique(c['s']): cm[s_] = c['y'][c['s'] == s_].mean()
    num = den = 0.0
    for s_ in np.unique(v['s']):
        if s_ in cm:
            m = v['s'] == s_; n = m.sum(); num += n * (v['y'][m].mean() - cm[s_]); den += n
    return num / den if den else None

def between(ds, spec, units, grp=None):
    per = collections.defaultdict(list); per_also = collections.defaultdict(list); st_ = spec.get('strata')
    for u in units:
        p = next((e for e in u.ev if e['kind'] == 'prompt' and e.get('arm') is not None), None)
        if p is None or (grp and spec['by'](p) != grp): continue
        if spec.get('itt') and p.get(spec['itt']): p = {**p, 'arm': p[spec['itt']]}  # intention to treat
        y = spec['outcome'](u, p)
        if y is not None: per[p['arm']].append((str(p.get(st_)), y) if st_ else y)
        if 'also' in spec:
            y2 = spec['also'][1](u, p)
            if y2 is not None: per_also[p['arm']].append((str(p.get(st_)), y2) if st_ else y2)
    arr = (lambda x: np.array(x, dtype=[('s', 'U32'), ('y', 'f8')])) if st_ else np.array
    out = []
    for label, P, strat in [(spec['name'], per, st_)] + ([(spec['also'][0], per_also, st_)] if 'also' in spec else []):
        mk = arr if strat else np.array
        c = mk(P.get(spec['control'], []))
        if len(c) < 10: continue
        cy = c['y'] if strat else c
        for a, v in sorted(P.items()):
            if a == spec['control'] or ('arms' in spec and a not in spec['arms']): continue
            v = mk(v)
            if len(v) < 10: continue
            vy = v['y'] if strat else v
            d = strat_diff(v, c); sd = np.sqrt(((len(vy) - 1) * vy.var(ddof=1) + (len(cy) - 1) * cy.var(ddof=1)) / (len(vy) + len(cy) - 2))
            B = 400 if len(v) + len(c) < 20000 else 200
            out.append({'dataset': ds, 'design': 'between people' + (f', within {strat}' if strat else ''), 'arm': a + (f' ({grp})' if grp else ''), 'group': grp, 'control': spec['control'], 'outcome': label,
                        'n_arm': len(v), 'n_control': len(c), 'control_mean': r3(cy.mean()), 'effect': r3(d), 'effect_ci95': ci(lambda g: strat_diff(g[0], g[1]), [v, c], B),
                        'relative': None if strat else (r3(d / cy.mean()) if cy.mean() else None), 'd': r3(d / sd) if sd else None})
    return out

def wcls(rows, ncov):
    """rows: [(person, y, a, p, *covariates)]. Returns (beta, se, df, people, decision points) for the move's effect."""
    people = sorted({r[0] for r in rows}); idx = {u: i for i, u in enumerate(people)}
    y = np.array([r[1] for r in rows], float); a = np.array([r[2] for r in rows], float); p = np.array([r[3] for r in rows], float)
    pt = a.mean()                                                    # the fixed probability the indicator is centered at
    w = np.where(a == 1, pt / p, (1 - pt) / (1 - p))
    X = np.column_stack([np.ones(len(y))] + [np.array([r[4 + j] for r in rows], float) for j in range(ncov)] + [a - pt])
    XtW = X.T * w; bread = np.linalg.inv(XtW @ X); beta = bread @ (XtW @ y); res = y - X @ beta
    g = np.array([idx[r[0]] for r in rows]); meat = np.zeros((X.shape[1],) * 2)
    for i in range(len(people)):
        m = g == i; sc = (X[m].T * (w[m] * res[m])).sum(axis=1); meat += np.outer(sc, sc)
    n = len(people); V = bread @ meat @ bread * n / (n - 1)
    return beta[-1], float(np.sqrt(V[-1, -1])), n - X.shape[1], n, len(y)

T975 = lambda df: 1.96 + 2.4 / df if df > 30 else {1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26, 10: 2.23, 12: 2.18, 15: 2.13, 20: 2.09, 25: 2.06, 30: 2.04}[min(k for k in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 20, 25, 30) if k >= df)]

def within(ds, spec, units):
    # one row per decision point: (person, outcome, arm, randomization probabilities, covariate)
    D = []
    for u in units:
        for p in u.ev:
            if p['kind'] != 'prompt': continue
            if spec.get('binary'): arm, probs = ('prompt' if p['prompted'] else spec['control']), {'prompt': p.get('p_prompt'), spec['control']: None if p.get('p_prompt') is None else 1 - p['p_prompt']}
            elif spec.get('factorial'): arm, probs = (p.get('arm'), bool(p['prompted'])), None
            else: arm, probs = p.get('arm'), p.get('p_arms')
            if arm is None or (not spec.get('binary') and p.get('arm') is None): continue
            if spec.get('need_p') and not probs: continue                # not randomized at this decision point
            y = spec['outcome'](u, p); c = spec['covar'](u, p) if 'covar' in spec else 0.0
            if y is not None and c is not None: D.append((u.ev[0]['unit'], float(y), arm, probs, p.get('p_prompt'), c))
    out = []
    if spec.get('factorial'): comps = [((f, True), (f, False)) for f in sorted({d[2][0] for d in D})]
    else: comps = [(a, spec['control']) for a in sorted({d[2] for d in D} - {spec['control']}) if 'arms' not in spec or a in spec['arms']]
    for a1, a0 in comps:
        rows = []
        for u, y, arm, probs, pp, c in D:
            if arm not in (a1, a0): continue
            if spec.get('factorial'): pr = pp if pp is not None else 0.5
            elif probs and probs.get(a1) and probs.get(a0): pr = probs[a1] / (probs[a1] + probs[a0])   # both arms possible at this decision point
            else: pr = None
            rows.append((u, y, float(arm == a1), pr, c))
        known = [r for r in rows if r[3] is not None and 0 < r[3] < 1]; assumed = False
        if len(known) >= 50: rows = known                                # only decision points randomized between these two arms with a recorded probability
        else:                                                            # no probabilities recorded anywhere: assume a constant one, the observed share
            sh = np.mean([r[2] for r in rows]); rows = [(u, y, a, sh, c) for u, y, a, _, c in rows]; assumed = True
        both = {u for u in {r[0] for r in rows} if len({r[2] for r in rows if r[0] == u}) == 2}
        if len({r[0] for r in rows}) < 8 or len({r[2] for r in rows}) < 2: continue
        beta, se, df, n, m = wcls(rows, 1 if 'covar' in spec else 0); t = T975(max(df, 1))
        y0 = np.array([r[1] for r in rows if r[2] == 0]); base = y0.mean(); sd = np.std([r[1] for r in rows], ddof=1)
        arm = f'{a1[0]}: yes' if spec.get('factorial') else a1; ctl = f'{a0[0]}: no' if spec.get('factorial') else a0
        out.append({'dataset': ds, 'design': 'within people', 'method': 'weighted centered least squares, SE clustered by person', 'arm': arm, 'control': ctl, 'outcome': spec['name'],
                    'n_arm': n, 'n_control': n, 'decision_points': m, 'probabilities_assumed': assumed, 'people_with_both': len(both), 'control_mean': r3(base), 'effect': r3(beta), 'effect_ci95': [r3(beta - t * se), r3(beta + t * se)],
                    'relative': r3(beta / base) if base and 'covar' not in spec else None, 'd': r3(beta / sd) if sd else None})
    return out

def run():
    E = dv.events(set(SPECS)); out = []
    for ds, ev in E.items():
        g = collections.defaultdict(list)
        for e in ev: g[e['unit']].append(e)
        del ev
        units = [U(v) for v in g.values()]; spec = SPECS[ds]
        if spec['design'] != 'between': rows = within(ds, spec, units)
        elif 'by' in spec: rows = [r for g_ in ('task goals', 'performance goals') for r in between(ds, spec, units, g_)]
        else: rows = between(ds, spec, units)
        if ds == 'stepup_gym' and os.path.exists(os.path.join(R, 'results/stepup_replication.json')):   # report the authors' own coefficients; ours did not reproduce them
            rep = json.load(open(os.path.join(R, 'results/stepup_replication.json'))); mine = {r['arm']: r for r in rows}
            k = float(np.median([r['d'] / r['effect'] for r in rows if r['effect'] and r['d']]))   # visits per week -> standard deviations, from our pooled SD
            rows = [{'dataset': ds, 'design': 'between people, within cohort', 'method': "the original authors' coefficients (main_coef.csv in their archive)", 'arm': a['arm'], 'control': 'Placebo Control',
                     'outcome': 'gym visits per week during the 4-week program (authors\' model)', 'n_arm': mine[a['arm']]['n_arm'] if a['arm'] in mine else None, 'n_control': mine[a['arm']]['n_control'] if a['arm'] in mine else None,
                     'control_mean': rep['52']['placebo_mean_visits_program_weeks'], 'effect': a['effect'], 'effect_ci95': a['ci95'], 'p': a['p'], 'relative': r3(a['effect'] / rep['52']['placebo_mean_visits_program_weeks']),
                     'd': r3(a['effect'] * k), 'our_estimate': mine[a['arm']]['effect'] if a['arm'] in mine else None} for a in rep['authors']]
        print(ds, len(rows), 'comparisons', flush=True); out += rows
    p = os.path.join(R, 'results/t6.json'); done = {r['dataset'] for r in out}
    if os.path.exists(p):                                                # events not on this machine: keep the earlier rows, marked
        old = [dict(r, stale=True) for r in json.load(open(p)) if r['dataset'] in SPECS and r['dataset'] not in done]
        print('kept from the earlier run:', sorted({r['dataset'] for r in old})); out += old
    return out

def sig(r): return r['effect_ci95'] is not None and (r['effect_ci95'][0] > 0 or r['effect_ci95'][1] < 0)

def md(T):
    L = ['# T6 What works: randomized moves and their effect on behavior', '', '> **⚠ Under revision (Dec 6, 2026).** Two independent reviews found serious problems in the claims and methods here. Read [GAPS.md](../docs/GAPS.md) before citing or acting on any result.', '',
         'Each row: one move (arm) against that trial\'s control. Between people = an RCT, each person gets one arm. Within people = micro-randomized, '
         'the same person gets the move at some decision points and not at others. Effect in the outcome\'s units, then as a share of the control mean. '
         '95% intervals: between people by resampling people; within people from the weighted, centered least-squares estimator (Boruvka et al. 2018) with standard errors clustered by person. '
         '**Bold** = the interval leaves out 0. Not adjusted for many arms. Code: `scripts/t6.py`.', '']
    for ds in sorted({r['dataset'] for r in T}):
        rs = [r for r in T if r['dataset'] == ds]; s = SPECS[ds]
        if rs[0].get('stale'): L += [f'## {ds}', '', '**Earlier method, not recomputed:** this dataset could not be rebuilt on the machine that made this file. Within-person rows here use the earlier per-person difference of means, which ignores randomization probabilities and availability.', '']
        else: L += [f'## {ds}', '']
        L += [f'{rs[0]["design"]}; outcome: {rs[0]["outcome"]}; control mean {rs[0]["control_mean"]}' + (f'. Paper: {s["paper"]}' if s.get('paper') else '') + '.' + (f' **Caveat:** {s["caveat"]}' if s.get('caveat') else ''), '']
        if len(rs) > 15:
            n = sum(sig(r) and r['effect'] > 0 for r in rs); m = sum(sig(r) and r['effect'] < 0 for r in rs)
            L += [f'{len(rs)} arms: {n} raise the outcome (interval above 0), {m} lower it. Top 10 and bottom 3 by effect:', '']
            rs = sorted(rs, key=lambda r: -r['effect']); rs = rs[:10] + rs[-3:]
        L += ['| Move | vs | Outcome | People | Effect (95%) | Relative | d |', '|---|---|---|---|---|---|---|']
        for r in rs:
            e = f'{r["effect"]:+} ({r["effect_ci95"][0]} to {r["effect_ci95"][1]})' if r['effect_ci95'] else f'{r["effect"]:+}'
            if sig(r): e = f'**{e}**'
            rel = f'{100 * r["relative"]:+.0f}%' if r['relative'] is not None else '-'
            L.append(f'| {r["arm"]} | {r["control"]} | {r["outcome"]} | {r["n_arm"]}' + (f' / {r["n_control"]}' if r['design'].startswith('between') else f' ({r["decision_points"]} decision points)' if r.get('decision_points') else '') + f' | {e} | {rel} | {r["d"]} |')
        L.append('')
    return '\n'.join(L)

if __name__ == '__main__':
    T = run()
    json.dump(T, open(os.path.join(R, 'results/t6.json'), 'w'), indent=1)
    open(os.path.join(R, 'results/T6.md'), 'w').write(md(T)); print(md(T))
