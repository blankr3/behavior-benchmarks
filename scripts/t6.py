"""T6 What works: effects of randomized moves (arms) on behavior, per trial.
uv run --with numpy python -I scripts/t6.py -> T6.md, t6.json

Two designs:
- between people (an RCT: each person gets one arm): arm mean minus control mean of a per-person outcome;
  95% interval by resampling people within each arm; d = difference / pooled SD.
- within people (micro-randomized: each person gets arms at many decision points): for each person, mean outcome
  after the move minus mean outcome after the control, averaged over people who had both; 95% by resampling people.
Each trial's outcome is defined once below (SPECS), from that trial's own primary measure where the data has it.
Effects are shown as the outcome's own units and as a share of the control mean. Not adjusted for multiple arms:
in a trial with many arms, read the count of arms whose interval leaves out 0, not the single best arm.
"""
import bisect, collections, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import derive as dv
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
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
                       caveat='Close to the paper\'s count: 24 to 27 of 53 arms raise visits here, depending on the resampling seed; the paper finds 24. Does not reproduce its ranking: the paper\'s top arm, '
                              'a bonus for returning after a missed workout (+27%), ranks about 23rd here. The paper uses person fixed effects over 52 weeks before; '
                              'this file keeps 8. Open: check the arm names and the outcome window against the paper\'s tables.',
                       outcome=lambda u, p: diff(u.mean('physical_activity.gym_visits', 'week', p['t'], p['t'] + 28), u.mean('physical_activity.gym_visits', 'week', -1e9, p['t'])),
                       name='gym visits per week, 4 program weeks minus the 8 weeks before', paper='Milkman et al. 2021, Nature 600:478 (StepUp megastudy)'),
    'gym_team': dict(design='between', control='control', arms={'individual incentive', 'team of two', 'team of three', 'community group'},
                     outcome=lambda u, p: u.mean('physical_activity.gym_visits', 'week', 21, 42), name='gym visits per week, 3 incentive weeks',
                     also=('after: weeks 4-6', lambda u, p: u.mean('physical_activity.gym_visits', 'week', 42, 63))),
    'college_goals': dict(design='between', control='control', outcome=lambda u, p: u.mean('study.course_grade_points', 'course', -1e9, 1e9),
                          name='course grade points', paper='Clark, Gill, Prowse & Rush 2020, REStat'),
    'savings_trial': dict(design='between', control='control', outcome=lambda u, p: u.mean('finance.spending', 'day', p['t'], 1e9),
                          name='daily spending after the start (lower = spent less)'),
    'habitwalk': dict(design='within', factorial=True, outcome=lambda u, p: u.day('physical_activity.brisk_walk_minutes', 'day', int(p['t'])),
                      name='brisk walking minutes that day'),
    'planning_studying': dict(design='within', control='none', outcome=lambda u, p: u.day('study.vocab_app_day', 'day', int(p['t']) + 1),
                              name='used the vocabulary app the next day (0/1)'),
    'procrastination_diaries': dict(design='within', control='none', outcome=lambda u, p: u.day('study.time', 'day', int(p['t'])),
                                    name='study time that day'),
    'steph_coach': dict(design='within', control='nothing', arms={'sdec', 'sinc', 'dec', 'inc'},
                        outcome=lambda u, p: u.mean('physical_activity.steps', 'day', int(p['t']), int(p['t']) + 7), name='mean daily steps, the next 7 days'),
    'sam_smoking': dict(design='within', control='none', outcome=lambda u, p: u.next('smoking_cessation.prep_activity_effort', 'since the previous session', p['t']),
                        name='effort on the preparation activity, next session'),
    'drink_less_mrt': dict(design='within', control='none', outcome=lambda u, p: u.at('app_engagement.open', 'app opened 8-9pm', p['t']),
                           name='app opened in the hour after 8pm (0/1)'),
    'staywell_mrt': dict(design='within', control='none', outcome=lambda u, p: first_report_after(u, p['t']), name='answered the next mood question (0/1)'),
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

def between(ds, spec, units):
    per = collections.defaultdict(list); per_also = collections.defaultdict(list); st_ = spec.get('strata')
    for u in units:
        p = next((e for e in u.ev if e['kind'] == 'prompt' and e.get('arm') is not None), None)
        if p is None: continue
        if spec.get('itt') and p.get(spec['itt']): p = {**p, 'arm': p[spec['itt']]}  # intention to treat
        y = spec['outcome'](u, p)
        if y is not None: per[p['arm']].append((str(p.get(st_)), y) if st_ else y)
        if 'also' in spec:
            y2 = spec['also'][1](u, p)
            if y2 is not None: per_also[p['arm']].append(y2)
    arr = (lambda x: np.array(x, dtype=[('s', 'U32'), ('y', 'f8')])) if st_ else np.array
    out = []
    for label, P, strat in [(spec['name'], per, st_)] + ([(spec['also'][0], per_also, None)] if 'also' in spec else []):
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
            out.append({'dataset': ds, 'design': 'between people' + (f', within {strat}' if strat else ''), 'arm': a, 'control': spec['control'], 'outcome': label,
                        'n_arm': len(v), 'n_control': len(c), 'control_mean': r3(cy.mean()), 'effect': r3(d), 'effect_ci95': ci(lambda g: strat_diff(g[0], g[1]), [v, c], B),
                        'relative': None if strat else (r3(d / cy.mean()) if cy.mean() else None), 'd': r3(d / sd) if sd else None})
    return out

def within(ds, spec, units):
    # per person: {arm: [outcomes]}; factorial designs compare prompted vs not within each factor
    per = collections.defaultdict(lambda: collections.defaultdict(list))
    for u in units:
        for p in u.ev:
            if p['kind'] != 'prompt' or p.get('arm') is None: continue
            if spec.get('factorial'): key = (p['arm'], bool(p['prompted']))
            else: key = (None, p['arm'])
            y = spec['outcome'](u, p)
            if y is not None: per[u.ev[0]['unit']][key].append(y)
    out = []
    if spec.get('factorial'):
        comps = sorted({(f, True, f, False) for v in per.values() for f, _ in v})
    else:
        arms = sorted({a for v in per.values() for _, a in v} - {spec['control']})
        comps = [(None, a, None, spec['control']) for a in arms if 'arms' not in spec or a in spec['arms']]
    for f1, a1, f2, a2 in comps:
        rows = [(np.mean(v[(f1, a1)]), np.mean(v[(f2, a2)])) for v in per.values() if v.get((f1, a1)) and v.get((f2, a2))]
        if len(rows) < 8: continue
        diffs = np.array([x - y for x, y in rows]); base = np.mean([y for _, y in rows])
        arm = f'{f1}: yes' if f1 else a1; ctl = f'{f2}: no' if f2 else a2
        out.append({'dataset': ds, 'design': 'within people', 'arm': arm, 'control': ctl, 'outcome': spec['name'], 'n_arm': len(rows), 'n_control': len(rows),
                    'control_mean': r3(base), 'effect': r3(diffs.mean()), 'effect_ci95': ci(lambda g: g[0].mean(), [diffs], 1000),
                    'relative': r3(diffs.mean() / base) if base else None, 'd': r3(diffs.mean() / diffs.std(ddof=1)) if diffs.std(ddof=1) else None})
    return out

def run():
    E = dv.events(set(SPECS)); out = []
    for ds, ev in E.items():
        g = collections.defaultdict(list)
        for e in ev: g[e['unit']].append(e)
        del ev
        units = [U(v) for v in g.values()]; spec = SPECS[ds]
        rows = between(ds, spec, units) if spec['design'] == 'between' else within(ds, spec, units)
        print(ds, len(rows), 'comparisons', flush=True); out += rows
    return out

def sig(r): return r['effect_ci95'] is not None and (r['effect_ci95'][0] > 0 or r['effect_ci95'][1] < 0)

def md(T):
    L = ['# T6 What works: randomized moves and their effect on behavior', '', '> **⚠ Under revision (Dec 6, 2026).** Two independent reviews found serious problems in the claims and methods here. Read [GAPS.md](GAPS.md) before citing or acting on any result.', '',
         'Each row: one move (arm) against that trial\'s control. Between people = an RCT, each person gets one arm. Within people = micro-randomized, '
         'the same person gets the move at some decision points and not at others. Effect in the outcome\'s units, then as a share of the control mean. '
         '95% intervals by resampling people. **Bold** = the interval leaves out 0. Not adjusted for many arms. Code: `scripts/t6.py`.', '']
    for ds in sorted({r['dataset'] for r in T}):
        rs = [r for r in T if r['dataset'] == ds]; s = SPECS[ds]
        L += [f'## {ds}', '', f'{rs[0]["design"]}; outcome: {rs[0]["outcome"]}; control mean {rs[0]["control_mean"]}' + (f'. Paper: {s["paper"]}' if s.get('paper') else '') + '.' + (f' **Caveat:** {s["caveat"]}' if s.get('caveat') else ''), '']
        if len(rs) > 15:
            n = sum(sig(r) and r['effect'] > 0 for r in rs); m = sum(sig(r) and r['effect'] < 0 for r in rs)
            L += [f'{len(rs)} arms: {n} raise the outcome (interval above 0), {m} lower it. Top 10 and bottom 3 by effect:', '']
            rs = sorted(rs, key=lambda r: -r['effect']); rs = rs[:10] + rs[-3:]
        L += ['| Move | vs | Outcome | People | Effect (95%) | Relative | d |', '|---|---|---|---|---|---|---|']
        for r in rs:
            e = f'{r["effect"]:+} ({r["effect_ci95"][0]} to {r["effect_ci95"][1]})' if r['effect_ci95'] else f'{r["effect"]:+}'
            if sig(r): e = f'**{e}**'
            rel = f'{100 * r["relative"]:+.0f}%' if r['relative'] is not None else '-'
            L.append(f'| {r["arm"]} | {r["control"]} | {r["outcome"]} | {r["n_arm"]}' + (f' / {r["n_control"]}' if r['design'].startswith('between') else '') + f' | {e} | {rel} | {r["d"]} |')
        L.append('')
    return '\n'.join(L)

if __name__ == '__main__':
    T = run()
    json.dump(T, open(os.path.join(R, 't6.json'), 'w'), indent=1)
    open(os.path.join(R, 'T6.md'), 'w').write(md(T)); print(md(T))
