"""Across datasets: one pooled estimate per question, with how much datasets disagree.
python3 -I scripts/synthesis.py -> SYNTHESIS.md, synthesis.json   (stdlib only; reads tasks.json, cross.json, validity.json, cards.json, t6.json)

Each dataset gives one estimate with a 95% interval (resampling people). They are pooled with a random-effects model
(DerSimonian-Laird; Knapp-Hartung interval): correlations on Fisher's z scale, AUROCs on the logit scale. Reported per question:
k datasets and their domains, the pooled estimate with its 95% interval, I2 (the share of the spread between datasets that
is real difference, not sampling noise) and the 95% prediction interval: where a new dataset would be expected to land.
The prediction interval is the cross-domain claim; the pooled interval alone is not.
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
J = lambda f: json.load(open(os.path.join(R, f)))
T95 = {1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26, 10: 2.23, 11: 2.20, 12: 2.18, 13: 2.16, 14: 2.14, 15: 2.13, 16: 2.12, 17: 2.11, 18: 2.10, 19: 2.09, 20: 2.09}
tq = lambda df: T95.get(df, 1.96 + 2.4 / df) if df >= 1 else float('nan')
clip = lambda x, lo, hi: min(hi, max(lo, x))
SCALES = {'rho': (lambda r: math.atanh(clip(r, -.999, .999)), math.tanh),
          'auroc': (lambda a: math.log(clip(a, .001, .999) / (1 - clip(a, .001, .999))), lambda x: 1 / (1 + math.exp(-x))),
          'raw': (lambda x: x, lambda x: x)}

def pool(items, scale):
    """items: [(dataset, estimate, [lo, hi])]. Returns the pooled estimate on the original scale."""
    f, inv = SCALES[scale]; ys, vs, used = [], [], []
    for ds, est, c in items:
        if est is None or not c or c[0] is None or c[1] is None or c[1] <= c[0]: continue
        se = (f(c[1]) - f(c[0])) / 3.92
        if se <= 0: continue
        ys.append(f(est)); vs.append(se * se); used.append(ds)
    k = len(ys)
    if k < 2: return None
    w = [1 / v for v in vs]; fe = sum(a * b for a, b in zip(w, ys)) / sum(w)
    Q = sum(a * (y - fe) ** 2 for a, y in zip(w, ys)); cc = sum(w) - sum(a * a for a in w) / sum(w)
    tau2 = max(0.0, (Q - (k - 1)) / cc) if cc > 0 else 0.0
    w = [1 / (v + tau2) for v in vs]; mu = sum(a * b for a, b in zip(w, ys)) / sum(w)
    q = sum(a * (y - mu) ** 2 for a, y in zip(w, ys)) / (k - 1)              # Knapp-Hartung, not allowed to shrink the interval
    se = math.sqrt(max(q, 1.0) / sum(w)); t = tq(k - 1)
    pi = tq(k - 2) * math.sqrt(tau2 + se * se) if k >= 3 else None
    r = lambda x: round(inv(x), 3)
    return {'k': k, 'datasets': used, 'pooled': r(mu), 'ci95': [r(mu - t * se), r(mu + t * se)], 'i2': round(max(0.0, (Q - (k - 1)) / Q), 2) if Q > 0 else 0.0,
            'prediction95': [r(mu - pi), r(mu + pi)] if pi is not None else None, 'range': [round(min(inv(y) for y in ys), 3), round(max(inv(y) for y in ys), 3)]}

def bh(ps, q=0.05):
    """Benjamini-Hochberg: which of many comparisons survive at a false discovery rate of q."""
    order = sorted(range(len(ps)), key=lambda i: ps[i]); keep = set(); cut = -1
    for rank, i in enumerate(order, 1):
        if ps[i] <= q * rank / len(ps): cut = rank
    return set(order[:cut]) if cut > 0 else keep

SAME_TARGET = {'leichter_leben'}   # the strength rating is also the target there: stronger intentions are harder to 'carry out' by construction
DROPOUT = {'t2_week1', 'week1_rho', 'report_early__report_late', 'report_early__enact_late', 'report_early__active_late'}   # people who stopped count as answering nothing later
MIXED = {'t1_past', 't1_cross'}     # pools self-set goals, deadlines set by others and books shelved to read

def questions(C):
    T, X, V, K, S = J('results/tasks.json'), J('results/cross.json'), J('results/validity.json'), J('results/cards.json'), J('results/t6.json')
    Q = []
    def add(key, question, scale, items, null, note=''):
        p = pool(items, scale)
        if p: Q.append({'items': items, 'key': key, 'question': question, 'scale': scale, 'null': null, 'note': note, **p, 'domains': sorted({C[d]['domain'] for d in p['datasets']})})
    b = lambda name: [(ds, v['baselines'][name]['auroc'], v['baselines'][name]['auroc_95']) for ds, v in T['t1'].items() if name in v['baselines'] and not (ds in SAME_TARGET and 'strength' in name)]
    add('t1_past', 'Does a person\'s own past rate of carrying out intentions tell which intention will be carried out next? (AUROC)', 'auroc', b("person's own past rate"), 0.5,
        'Mostly a between-person signal: who follows through, not which day. "Intention" covers self-set daily goals, course deadlines and books shelved to read.')
    add('t1_cross', 'Does a model trained only on other datasets do the same? (AUROC, logistic regression, none of the test dataset seen)', 'auroc', b('logistic regression, trained on the other datasets'), 0.5,
        'The model leans on the past-rate feature, which means the same thing everywhere. This shows the feature transfers, not that anything richer does.')
    add('t1_strength', 'Does rated intention strength alone tell which intention will be carried out? (AUROC)', 'auroc', b('intention strength alone'), 0.5,
        'Leichter Leben is left out: its strength rating is also its target. Two datasets cannot settle this either way.')
    def enough(v):
        n = round(v['people'] * v['quiet_later']); return min(n, v['people'] - n) >= 10
    t2 = [(ds, v['week-1 answer rate (no training)']['auroc'], v['week-1 answer rate (no training)']['auroc_95']) for ds, v in T['t2'].items() if enough(v)]
    add('t2_week1', 'Does the week-1 answer rate tell who will answer under half in weeks 2-4? (AUROC, no training; datasets with 10+ people in each class)', 'auroc', t2, 0.5,
        f'{len(T["t2"]) - len(t2)} of {len(T["t2"])} datasets have fewer than 10 people in one class and are left out. Partly mechanical: someone who stopped in week 1 is already quiet.')
    add('week1_rho', 'How strongly does week-1 answering go with answering in weeks 2-4, across people? (Spearman rho)', 'rho',
        [(ds, a.get('week1_predicts_weeks_2_4_rho'), a.get('week1_95')) for ds, a in X['answering'].items()], 0.0)
    lab = {('report_early', 'report_late'): 'Report rate in days 0-13 vs days 14-27', ('enact_early', 'enact_late'): 'Enactment rate in days 0-13 vs days 14-27',
           ('report_early', 'enact_late'): 'Early report rate vs later enactment rate', ('report_early', 'active_late'): 'Early report rate vs still active later',
           ('strength_early', 'enact_late'): 'Early rated intention strength vs later enactment rate', ('recovery_early', 'enact_late'): 'Early return-after-a-miss vs later enactment rate'}
    notes = {'recovery_early': 'It predicts, but not beyond the plain enactment rate: see the partial rho below.',
             'report_early': 'People who stop entirely count as answering nothing later, so part of this is dropout, not a steady habit of answering.'}
    for (e, l), name in lab.items():
        add(f'{e}__{l}', name + ' (Spearman rho across people)', 'rho', [(v['dataset'], v['rho'], v['ci95']) for v in V['validity'] if (v['early'], v['later']) == (e, l) and not (e == 'strength_early' and v['dataset'] in SAME_TARGET)], 0.0,
            notes.get(e, '') if l != 'active_late' else '')
    add('recovery_partial', 'Does return-after-a-miss add anything beyond the enactment rate? (partial rho with later enactment)', 'rho',
        [(v['dataset'], v['partial_rho'], v['partial_ci95']) for v in V['validity'] if (v['early'], v['later']) == ('recovery_early', 'enact_late')], 0.0)
    add('strength_between', 'Do people who rate their intentions stronger carry out more of them? (rho across people)', 'rho',
        [(v['dataset'], v['between_people_rho'], v.get('between_ci95')) for v in K['intention_behavior'] if v['dataset'] not in SAME_TARGET], 0.0)
    if os.path.exists(os.path.join(R, 'results/revision.json')):                 # corrected measures (scripts/revision.py), on the datasets that could be rebuilt
        X = J('results/revision.json'); rv = lambda an, who: [(x['dataset'], x['est'], x['ci95']) for x in X if x['analysis'] == an and x['who'] == who]
        stay = 'still active on day 28 or later'; past = 'past rate tells whether the next self-set intention is carried out (AUROC)'
        add('rev_report_stay', 'Among people who stayed: answer rate in days 0-13 vs days 14-27 (Spearman rho)', 'rho', rv('report rate, days 0-13 vs 14-27', stay), 0.0, 'Corrected for dropout: only people still active on day 28 or later.')
        add('rev_enact_stay', 'Among people who stayed: follow-through rate in days 0-13 vs days 14-27 (Spearman rho)', 'rho', rv('enactment rate, days 0-13 vs 14-27', stay), 0.0)
        add('rev_week1_stay', 'Among people who stayed: does the week-1 answer rate tell who answers under half in weeks 2-4? (AUROC)', 'auroc', rv('week-1 answer rate tells who answers under half in weeks 2-4 (AUROC)', stay), 0.5)
        add('rev_gone', 'Does the week-1 answer rate tell who is gone by day 28, of people still being asked? (AUROC)', 'auroc', rv('week-1 answer rate tells who is gone by day 28 (AUROC)', 'asked on day 28 or later'), 0.5, 'Partly mechanical: someone who answered nothing in week 1 has often already left.')
        add('rev_past_across', 'Self-set intentions only: does the past rate, from resolved intentions, tell whether the next is carried out? Across everyone (AUROC)', 'auroc', rv(past, 'across everyone: mostly who follows through'), 0.5, 'Mostly who follows through, not which day.')
        add('rev_past_within', 'The same within each person: which day (mean per-person AUROC)', 'auroc', rv(past, 'within each person: which day'), 0.5,
            'Below 0.5 is expected by construction (a run of successes raises the past rate just before a failure): read as no day-level signal.')
    step = [(t['arm'], t['effect'], t['effect_ci95']) for t in S if t['dataset'] == 'stepup_gym' and t.get('effect_ci95')]
    p = pool(step, 'raw')
    if p: Q.append({'key': 'stepup_arms', 'question': 'StepUp megastudy: the average program arm vs placebo (gym visits per week, the original authors\' coefficients)', 'scale': 'raw', 'null': 0.0,
                    'note': 'One trial, many arms: this is the spread across interventions in one population, not across datasets.', **{**p, 'datasets': ['stepup_gym']}, 'domains': ['physical activity']})
    return Q, S

def sensitivity(q, C):
    """Pooled estimate with each dataset left out in turn, and with each domain left out in turn."""
    out = lambda c: bool(c) and (c[0] > q['null'] or c[1] < q['null']); it = [i for i in q['items'] if i[0] in q['datasets']]
    def span(groups):
        ps = [p for p in (pool([i for i in it if i[0] not in g], q['scale']) for g in groups) if p]
        return {'lowest': min(p['pooled'] for p in ps), 'highest': max(p['pooled'] for p in ps), 'always_clear_of_no_effect': all(out(p['ci95']) for p in ps)} if ps else None
    doms = {}
    for d in q['datasets']: doms.setdefault(C[d]['domain'], set()).add(d)
    return {'leave_one_dataset_out': span([{d} for d in q['datasets']]) if q['k'] >= 3 else None, 'leave_one_domain_out': span(list(doms.values())) if len(doms) >= 2 and q['k'] >= 3 else None}

def grade(q):
    out = lambda c: c and (c[0] > q['null'] or c[1] < q['null'])
    if q['key'] == 'stepup_arms': return 'C'
    if q['key'] == 'rev_past_within': return 'C'                           # an artifact of the measure, not a finding
    if q['key'] in DROPOUT | MIXED: return 'B' if q['k'] >= 3 and out(q['ci95']) else 'C'   # a known flaw in the measure: never A
    if q['k'] >= 5 and len(q['domains']) >= 3 and out(q['ci95']) and out(q['prediction95']): return 'A'
    if q['k'] >= 3 and out(q['ci95']): return 'B'
    return 'C'

def descriptives(C):
    """Things with no interval per dataset: shown as spread, not pooled."""
    T, K = J('results/tasks.json'), J('results/cards.json'); med = lambda v: sorted(v)[len(v) // 2]
    D = []
    for m in ('report rate', 'enactment rate', 'lapse recovery', 'reply latency', 'prompt burden'):
        v = [c['reliability'] for c in K['cards'] if c['metric'] == m and c.get('reliability') is not None]
        if v: D.append((f'Reliability of {m} (odd vs even days, stepped up)', len(v), med(v), min(v), max(v), sum(x >= .7 for x in v)))
    best = [min(v["mase (1.0 = yesterday's value)"]['7-day mean'], v["mase (1.0 = yesterday's value)"]['ridge on lags']) for v in T['t5'].values()]
    gap = [max(v['baselines']['logistic regression']['auroc'], v['baselines']['gradient boosting']['auroc']) - v['baselines']['logistic regression, trained on the other datasets']['auroc'] for v in T['t1'].values() if 'logistic regression, trained on the other datasets' in v['baselines']]
    g4 = [v['bag of words, in-domain']['kappa'] - v['bag of words, trained on the other datasets']['kappa'] for v in T['t4'].values()]
    en = [v['enacted'] for v in T['t1'].values()]
    return D, {'t5_best_mase': (len(best), med(best), min(best), max(best), sum(x < 1 for x in best)), 't1_gap': (len(gap), round(med(gap), 3), round(min(gap), 3), round(max(gap), 3)),
               't4_gap': (len(g4), round(med(g4), 3), round(min(g4), 3), round(max(g4), 3)), 'enacted': (len(en), med(en), min(en), max(en))}

def multiplicity(S):
    rows = []
    for t in S:
        c = t.get('effect_ci95')
        if not c or c[1] <= c[0]: continue
        z = t['effect'] / ((c[1] - c[0]) / 3.92); p = math.erfc(abs(z) / math.sqrt(2)); rows.append((t, p, c[0] > 0 or c[1] < 0))
    keep = bh([p for _, p, _ in rows])
    return rows, keep

def md(Q, D, X, rows, keep):
    f = lambda q, c: '-' if not c else f'{c[0]} to {c[1]}'
    L = ['# Across datasets: what holds, and how far', '', '> **⚠ Under revision (Dec 6, 2026).** Two independent reviews found serious problems in the claims and methods here. Read [GAPS.md](../docs/GAPS.md) before citing or acting on any result.', '',
         'Each dataset gives one estimate per question; here they are pooled, with how much the datasets disagree. Read the **prediction interval**: it is where a new dataset, from a domain not in the pool, would be expected to land. '
         'A pooled interval that leaves out "no effect" says the average is real; a prediction interval that leaves it out says the result should hold in the next dataset too. Method and code: `scripts/synthesis.py`.', '',
         'Grade: **A** = 5+ datasets from 3+ domains, and both intervals leave out "no effect". **B** = 3+ datasets and the pooled interval leaves it out, but a new dataset could show nothing. **C** = too few datasets, or the pooled interval includes "no effect". '
         'A question whose measure has a known flaw is never graded A: † = people who dropped out count as answering nothing later, which inflates it (corrected versions on fewer datasets: [REVISION.md](REVISION.md)); '
         '‡ = "intention" mixes self-set goals, deadlines set by others and books shelved to read. The questions and the grading rule were set after seeing the data ([PROTOCOL.md](../docs/PROTOCOL.md) fixes them from here on).', '',
         '| Grade | Question | Datasets (domains) | Pooled (95%) | Range | Disagreement (I2) | A new dataset (95% prediction) |', '|---|---|---|---|---|---|---|']
    for q in sorted(Q, key=lambda q: (q['grade'], -q['k'])):
        mark = ' †' if q['key'] in DROPOUT else ' ‡' if q['key'] in MIXED else ' (corrected)' if q['key'].startswith('rev_') else ''
        L.append(f'| {q["grade"]} | {q["question"]}{mark} | {q["k"]} ({len(q["domains"])}) | **{q["pooled"]}** ({f(q, q["ci95"])}) | {q["range"][0]} to {q["range"][1]} | {q["i2"] * 100:.0f}% | {f(q, q["prediction95"])} |')
    L += ['', '"No effect" is 0.5 for AUROC and 0 for rho. Notes:', ''] + [f'- {q["question"].split("?")[0].split(" (")[0]}: {q["note"]}' for q in Q if q['note']]
    L += ['', '## Does it depend on one dataset or one domain?', '', 'The pooled estimate recomputed with each dataset left out in turn, then each domain. "Holds" = the pooled interval leaves out "no effect" every time.', '',
          '| Question | Pooled | Leaving out one dataset | Holds | Leaving out one domain | Holds |', '|---|---|---|---|---|---|']
    for q in sorted(Q, key=lambda q: (q['grade'], -q['k'])):
        a, b = q['sensitivity']['leave_one_dataset_out'], q['sensitivity']['leave_one_domain_out']
        if not a or q['key'] == 'stepup_arms': continue
        g = lambda x: (f'{x["lowest"]} to {x["highest"]}', 'yes' if x['always_clear_of_no_effect'] else 'no') if x else ('-', '-')
        L.append(f'| {q["question"].split(" (")[0]} | {q["pooled"]} | {g(a)[0]} | {g(a)[1]} | {g(b)[0]} | {g(b)[1]} |')
    L += ['', '## Shown as spread, not pooled', '', 'These have no interval per dataset yet, so only the middle and the range are given.', '', '| What | Datasets | Median | Range | Note |', '|---|---|---|---|---|']
    for name, k, m, lo, hi, ok in D: L.append(f'| {name} | {k} | {m} | {lo} to {hi} | {ok} of {k} at 0.7 or more |')
    k, m, lo, hi, ok = X['t5_best_mase']; L.append(f'| Tomorrow\'s behavior: best simple forecast, error relative to "same as yesterday" | {k} | {m} | {lo} to {hi} | {ok} of {k} beat it |')
    k, m, lo, hi = X['t1_gap']; L.append(f'| Enactment: best model trained here minus model trained elsewhere (AUROC) | {k} | {m} | {lo} to {hi} | the cost of never having seen the dataset |')
    k, m, lo, hi = X['t4_gap']; L.append(f'| Helper acts: bag of words trained here minus trained elsewhere (kappa) | {k} | {m} | {lo} to {hi} | |')
    k, m, lo, hi = X['enacted']; L.append(f'| Share of intentions carried out | {k} | {m} | {lo} to {hi} | levels are not comparable: each dataset defines "carried out" its own way |')
    n = len(rows); sig = sum(s for _, _, s in rows)
    rest = [(t, p_, s_) for t, p_, s_ in rows if t['dataset'] != 'stepup_gym']; keep2 = bh([p_ for _, p_, _ in rest]); stale = sorted({t['dataset'] for t, _, _ in rows if t.get('stale')})
    L += ['', '## Randomized moves: many comparisons', '',
          f'{n} arm-vs-control comparisons in {len({t["dataset"] for t, _, _ in rows})} trials. {sig} have a 95% interval that leaves out 0; about {n * 0.05:.0f} would by chance alone. '
          f'Holding the share of false discoveries to 5% (Benjamini-Hochberg), **{len(keep)}** remain:', '', '| Trial | Move | vs | Outcome | Effect (95%) |', '|---|---|---|---|---|']
    for i in sorted(keep, key=lambda i: (rows[i][0]['dataset'], -abs(rows[i][0].get('d') or 0))):
        t = rows[i][0]; L.append(f'| {t["dataset"]} | {t["arm"]} | {t["control"]} | {t["outcome"]} | {t["effect"]:+} ({t["effect_ci95"][0]} to {t["effect_ci95"][1]}) |')
    L += ['', f'**Without the gym megastudy (StepUp):** {len(rest)} comparisons in {len({t["dataset"] for t, _, _ in rest})} trials, {sum(s_ for _, _, s_ in rest)} with an interval that leaves out 0, **{len(keep2)}** after the same correction: '
          + ('; '.join(f'{rest[i][0]["dataset"]}, {rest[i][0]["arm"]} ({rest[i][0]["effect"]:+})' for i in sorted(keep2, key=lambda i: rest[i][0]['dataset'])) or 'none') + '.', '',
          'Limits. The p-values come from the intervals under a normal approximation, so treat the cut as approximate. The 53 StepUp arms share one control group, so their estimates rise and fall together; '
          'the correction used here stays valid under that kind of positive dependence, but the count of "survivors" from one trial is not that many independent findings. '
          'The StepUp rows are the original authors\' coefficients from their archive; our own re-analysis did not reproduce them (correlation 0.52; see T6.md and stepup_replication.json).'
          + (f' Not recomputed on the last run, because the events were not on that machine: {", ".join(stale)}; their within-person rows still use the earlier estimator.' if stale else ''), '']
    return '\n'.join(L)

if __name__ == '__main__':
    C = J('catalog.json'); Q, S = questions(C)
    for q in Q: q['grade'] = grade(q); q['sensitivity'] = sensitivity(q, C) if 'items' in q else {'leave_one_dataset_out': None, 'leave_one_domain_out': None}; q.pop('items', None)
    D, X = descriptives(C); rows, keep = multiplicity(S)
    json.dump({'questions': Q, 'spread': {'reliability': D, **X}, 'comparisons': len(rows), 'nominal': sum(s for _, _, s in rows), 'after_fdr': len(keep)}, open(os.path.join(R, 'results/synthesis.json'), 'w'), indent=1)
    out = md(Q, D, X, rows, keep); open(os.path.join(R, 'results/SYNTHESIS.md'), 'w').write(out); print(out)
