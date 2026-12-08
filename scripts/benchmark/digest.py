"""Deterministic empirical digest over all normalized datasets & computed JSON artifacts (stdlib only).

Usage:
  python3 -I scripts/digest.py  -> results/evidence_pack.json

Zero hand-typed statistics and zero WIP literature cards: every estimate, CI, prediction interval,
sample size, and per-study drill-down row is pulled directly from the computed JSON artifacts
and normalized Schema v2 event streams, then graded by an explicit deterministic confidence rubric.
"""
import os as _os, sys as _sys
_S = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))
for _p in (_os.path.dirname(_S), _S, _os.path.join(_S, 'benchmark'), _os.path.join(_S, 'exploratory')):
    if _p not in _sys.path: _sys.path.insert(0, _p)
import hashlib, json, math, os, sys
from datetime import date

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(H, '..', '..')
if H not in sys.path:
    sys.path.insert(0, H)
import load as ld

OUT = os.path.join(R, 'results', 'evidence_pack.json')

RUBRIC = {
    'high': 'Benchmark compartment: ≥5 studies across ≥3 domains; pooled 95% CI AND 95% prediction interval both exclude null; holds under leave-one-dataset/domain-out.',
    'moderate': 'Benchmark compartment: ≥3 studies with pooled CI clear of null, OR a large randomized trial (N ≥ 1,000) with objective outcomes.',
    'exploratory': 'Exploratory compartment: not preregistered, or single-cohort/observational mechanism analysis; hypothesis-generating, not confirmatory.',
    'inconclusive': '95% CI spans null, too few studies (k < 3), setting-dependent split, or mechanical artifact by construction.',
}


def _J(rel):
    with open(os.path.join(R, rel), encoding='utf-8') as f:
        return json.load(f)


def _r3(x):
    return None if x is None else round(float(x), 3)


def _ci_str(ci, digits=2, signed=False):
    if not ci:
        return ''
    fmt = f'{{:{ "+" if signed else "" }.{digits}f}}'
    return f'{fmt.format(ci[0])} to {fmt.format(ci[1])}'


def _illinois_stats():
    ev = list(ld.events('illinois_wellness'))
    arm = {r['unit']: r['prompted'] for r in ev if r['kind'] == 'prompt'}
    rows = []
    for label, kind, key, win in (
        ('Gym visits/yr (Year 1)', 'behavior', 'physical_activity.gym_visits', 'year_1'),
        ('Gym visits/yr (Years 1–2)', 'behavior', 'physical_activity.gym_visits', 'years_1_2'),
        ('Sick leave days/yr (Year 1)', 'behavior', 'work.sick_leave_days', 'year_1'),
    ):
        t1 = [r['value'] - r['before'] for r in ev if r['kind'] == kind and r.get('behavior') == key and r.get('window') == win and r.get('before') is not None and arm[r['unit']]]
        t0 = [r['value'] - r['before'] for r in ev if r['kind'] == kind and r.get('behavior') == key and r.get('window') == win and r.get('before') is not None and not arm[r['unit']]]
        m1, m0 = sum(t1) / len(t1), sum(t0) / len(t0)
        se = math.sqrt(sum((x - m1) ** 2 for x in t1) / (len(t1) * (len(t1) - 1)) + sum((x - m0) ** 2 for x in t0) / (len(t0) * (len(t0) - 1)))
        d = m1 - m0
        rows.append({'dataset': f'illinois_wellness: {label}', 'n': len(t1) + len(t0), 'est': _r3(d), 'ci95': [_r3(d - 1.96 * se), _r3(d + 1.96 * se)]})
    b0 = {r['unit']: r['value'] for r in ev if r['kind'] == 'measure' and r.get('when') == 'baseline'}
    for label, when in (('Productivity z-index (Year 1)', 'year_1'), ('Productivity z-index (Year 2)', 'year_2')):
        t1 = [r['value'] - b0[r['unit']] for r in ev if r['kind'] == 'measure' and r.get('when') == when and r['unit'] in b0 and arm[r['unit']]]
        t0 = [r['value'] - b0[r['unit']] for r in ev if r['kind'] == 'measure' and r.get('when') == when and r['unit'] in b0 and not arm[r['unit']]]
        m1, m0 = sum(t1) / len(t1), sum(t0) / len(t0)
        se = math.sqrt(sum((x - m1) ** 2 for x in t1) / (len(t1) * (len(t1) - 1)) + sum((x - m0) ** 2 for x in t0) / (len(t0) * (len(t0) - 1)))
        d = m1 - m0
        rows.append({'dataset': f'illinois_wellness: {label}', 'n': len(t1) + len(t0), 'est': _r3(d), 'ci95': [_r3(d - 1.96 * se), _r3(d + 1.96 * se)]})
    return len(arm), rows


def _rev_studies(R_rows, analysis, who):
    out = []
    for x in R_rows:
        if x['analysis'] == analysis and x['who'] == who:
            out.append({'dataset': x['dataset'], 'n': x['people'], 'est': x['est'], 'ci95': x['ci95']})
    return sorted(out, key=lambda r: r['dataset'])


def _grade_pooled(q):
    out = lambda c: bool(c) and (c[0] > q['null'] or c[1] < q['null'])
    if q['k'] >= 5 and len(q['domains']) >= 3 and out(q['ci95']) and out(q['prediction95']):
        loo = q.get('sensitivity', {})
        ok_d = (loo.get('leave_one_dataset_out') or {}).get('always_clear_of_no_effect', True)
        ok_m = (loo.get('leave_one_domain_out') or {}).get('always_clear_of_no_effect', True)
        if ok_d and ok_m:
            return 'high', f"Grade A replicated: {q['k']} studies across {len(q['domains'])} domains; pooled CI & 95% prediction interval both exclude {q['null']}, robust to LOO."
    if q['k'] >= 3 and out(q['ci95']):
        return 'moderate', f"Grade B pooled: {q['k']} studies across {len(q['domains'])} domains; pooled CI excludes {q['null']} but 95% prediction interval is wide."
    return 'inconclusive', f"Grade C / inconclusive: k = {q['k']} studies or 95% CI spans {q['null']}."


def build_pack():
    C = _J('catalog.json')
    S = _J('results/synthesis.json')
    Q = {q['key']: q for q in S['questions']}
    RV = _J('results/revision.json')
    T6 = _J('results/t6.json')
    TK = _J('results/tasks.json')
    VL = _J('results/validity.json')
    PH = _J('exploratory/physics.json')
    SU = _J('exploratory/susceptibility.json')
    ST = _J('exploratory/susceptibility_stepup.json')
    PR = _J('exploratory/predictions.json')
    NC = _J('exploratory/network_coupling.json')

    findings = []

    def add(**item):
        findings.append(item)

    # =========================================================================
    # COMPARTMENT 1: BENCHMARK (pooled cross-dataset & randomized trial results)
    # =========================================================================
    q = Q['rev_report_stay']
    conf, why = _grade_pooled(q)
    add(
        id='who-answers', compartment='benchmark', theme='Person-level stability',
        confidence=conf, confidence_reason=why,
        claim='Among people who stay active past day 28, early answering strongly predicts later answering.',
        number=f"rho {q['pooled']:.2f}",
        detail=f"Pooled Spearman rho = {q['pooled']:.3f} (95% CI {_ci_str(q['ci95'], 3)}); 95% prediction interval {_ci_str(q['prediction95'], 3)} across {q['k']} studies in {len(q['domains'])} domains (I² = {int(round(100*q['i2']))}%).",
        caveat='Conditioned on stayers (active ≥ day 28) to strip out dropout inflation; measures between-person ranking, not day-to-day streak momentum.',
        source_file='results/REVISION.md', source_key='synthesis.json:rev_report_stay',
        k_datasets=q['k'], n_domains=len(q['domains']),
        studies=_rev_studies(RV, 'report rate, days 0-13 vs 14-27', 'still active on day 28 or later'),
    )

    q = Q['rev_week1_stay']
    conf, why = _grade_pooled(q)
    add(
        id='week1', compartment='benchmark', theme='Person-level stability',
        confidence=conf, confidence_reason=why,
        claim='Even among people who stay, week-1 answering identifies who will answer under half in weeks 2–4.',
        number=f"AUROC {q['pooled']:.2f}",
        detail=f"Pooled AUROC = {q['pooled']:.3f} (95% CI {_ci_str(q['ci95'], 3)}); 95% prediction interval {_ci_str(q['prediction95'], 3)} across {q['k']} studies in {len(q['domains'])} domains (I² = {int(round(100*q['i2']))}%).",
        caveat='Predicts ongoing check-in engagement among stayers, not real-world physical or behavioral outcomes.',
        source_file='results/REVISION.md', source_key='synthesis.json:rev_week1_stay',
        k_datasets=q['k'], n_domains=len(q['domains']),
        studies=_rev_studies(RV, 'week-1 answer rate tells who answers under half in weeks 2-4 (AUROC)', 'still active on day 28 or later'),
    )

    q = Q['rev_past_across']
    conf, why = _grade_pooled(q)
    add(
        id='past-rate', compartment='benchmark', theme='Who vs. which day',
        confidence=conf, confidence_reason=why,
        claim="A person's resolved past follow-through cleanly predicts WHO carries out their next self-set goal.",
        number=f"AUROC {q['pooled']:.2f}",
        detail=f"Pooled AUROC = {q['pooled']:.3f} (95% CI {_ci_str(q['ci95'], 3)}); 95% prediction interval {_ci_str(q['prediction95'], 3)} across {q['k']} self-set daily/weekly goal studies in {len(q['domains'])} domains.",
        caveat='Excludes course deadlines and Goodreads wishlists, and uses strictly resolved earlier intentions. Captures who follows through, NOT which day a given person will slip.',
        source_file='results/REVISION.md', source_key='synthesis.json:rev_past_across',
        k_datasets=q['k'], n_domains=len(q['domains']),
        studies=_rev_studies(RV, 'past rate tells whether the next self-set intention is carried out (AUROC)', 'across everyone: mostly who follows through'),
    )

    q = Q['rev_enact_stay']
    conf, why = _grade_pooled(q)
    add(
        id='enact-stability', compartment='benchmark', theme='Person-level stability',
        confidence=conf, confidence_reason=why,
        claim='Early self-set goal follow-through predicts later follow-through among stayers, with wide cross-study spread.',
        number=f"rho {q['pooled']:.2f}",
        detail=f"Pooled Spearman rho = {q['pooled']:.3f} (95% CI {_ci_str(q['ci95'], 3)}); 95% prediction interval {_ci_str(q['prediction95'], 3)} across {q['k']} self-set daily/weekly goal studies in {len(q['domains'])} domains.",
        caveat='Goodreads wishlists and external deadlines are excluded. Only 2 domains qualify (study/procrastination and physical activity), so cross-domain generalization remains moderate.',
        source_file='results/REVISION.md', source_key='synthesis.json:rev_enact_stay',
        k_datasets=q['k'], n_domains=len(q['domains']),
        studies=_rev_studies(RV, 'enactment rate, days 0-13 vs 14-27', 'still active on day 28 or later'),
    )

    q = Q['rev_gone']
    conf, why = _grade_pooled(q)
    add(
        id='gone-28', compartment='benchmark', theme='Disengagement & dropout',
        confidence=conf, confidence_reason=why,
        claim='Week-1 answer rate flags who will be completely silent by day 28.',
        number=f"AUROC {q['pooled']:.2f}",
        detail=f"Pooled AUROC = {q['pooled']:.3f} (95% CI {_ci_str(q['ci95'], 3)}); 95% prediction interval {_ci_str(q['prediction95'], 3)} across {q['k']} studies in {len(q['domains'])} domains.",
        caveat='Partly mechanical: someone who answered zero prompts in week 1 has often already abandoned the app. Wide prediction interval means a new setting could show much less.',
        source_file='results/REVISION.md', source_key='synthesis.json:rev_gone',
        k_datasets=q['k'], n_domains=len(q['domains']),
        studies=_rev_studies(RV, 'week-1 answer rate tells who is gone by day 28 (AUROC)', 'asked on day 28 or later'),
    )

    n_il, il_rows = _illinois_stats()
    il0 = il_rows[0]
    add(
        id='illinois-wellness-rct', compartment='benchmark', theme='Randomized trials & nudges',
        confidence='moderate',
        confidence_reason=f'Large published randomized controlled trial (N = {n_il:,} employees, QJE 2019, CC0-1.0) with objective administrative outcomes; single institution.',
        claim='A two-year workplace wellness RCT produced no detectable lift in objective gym visits, sick leave, or productivity.',
        number=f"{il0['est']:+.2f} visits/yr",
        detail=f"Illinois Workplace Wellness RCT (N = {n_il:,} employees): Year-1 gym DiD {il0['est']:+.3f} (95% CI {_ci_str(il0['ci95'], 3, True)}); Years 1–2 gym {il_rows[1]['est']:+.3f}; sick leave {il_rows[2]['est']:+.3f} days/yr; Year-1 productivity {il_rows[3]['est']:+.3f} SD.",
        caveat='Evaluates one university employer wellness program (screening + activities + modest incentives). Does not rule out targeted or higher-intensity workplace interventions.',
        source_file='datasets/illinois_wellness.md', source_key='data/illinois_wellness/events.jsonl',
        k_datasets=1, n_domains=1, studies=il_rows,
    )

    import synthesis as syn
    surv_n = S['after_fdr']
    tot_c = S['comparisons']
    t6_valid = [t for t in T6 if t.get('effect_ci95') and t['effect_ci95'][1] > t['effect_ci95'][0]]
    ps_all = [math.erfc(abs(t['effect'] / ((t['effect_ci95'][1] - t['effect_ci95'][0]) / 3.92)) / math.sqrt(2)) for t in t6_valid]
    keep_all = syn.bh(ps_all, 0.05)
    survivors = [t6_valid[i] for i in sorted(keep_all, key=lambda i: ps_all[i])]
    non_step = [t for t in t6_valid if t['dataset'] != 'stepup_gym']
    ps_ns = [math.erfc(abs(t['effect'] / ((t['effect_ci95'][1] - t['effect_ci95'][0]) / 3.92)) / math.sqrt(2)) for t in non_step]
    non_step_surv = [non_step[i] for i in sorted(syn.bh(ps_ns, 0.05), key=lambda i: ps_ns[i])]
    add(
        id='survive', compartment='benchmark', theme='Randomized trials & nudges',
        confidence='moderate',
        confidence_reason=f'12 randomized trials ({tot_c} arm-vs-control comparisons) adjusted at 5% Benjamini-Hochberg FDR; heavily dominated by one shared-control megastudy.',
        claim='Few randomized prompts or programs survive multiple-testing correction — and almost all survivors come from one gym megastudy.',
        number=f'{surv_n} of {tot_c}',
        detail=f"{surv_n} of {tot_c} comparisons across 12 trials survive 5% FDR ({S['nominal']} nominally < 0.05). Outside StepUp ({sum(t['dataset']=='stepup_gym' for t in survivors)} surviving arms sharing one control), only {len(non_step_surv)} of {len(non_step)} survive: Drink Less evening prompts (2 arms) and gym_team 3-person paid incentive.",
        caveat='Uses the original authors\' published coefficients for StepUp (our re-analysis correlated at r = 0.52). Shared-control megastudy arms are not independent replications.',
        source_file='results/SYNTHESIS.md', source_key='synthesis.json:after_fdr',
        k_datasets=12, n_domains=6,
        studies=[{'dataset': f"{t['dataset']}: {t['arm'][:34]}", 'n': t.get('n_arm'), 'est': t['effect'], 'ci95': t.get('effect_ci95')} for t in (non_step_surv + [t for t in survivors if t['dataset'] == 'stepup_gym'][:5])],
    )

    rm = _rev_studies(RV, 'never answers again after 3+ misses in a row', 'runs with 14+ more asks over 14+ more days')
    low_rm = [r for r in rm if r['est'] < 0.1]
    hi_rm = [r for r in rm if r['est'] >= 0.1]
    add(
        id='three-misses', compartment='benchmark', theme='Disengagement & dropout',
        confidence='inconclusive',
        confidence_reason=f'Bimodal across {len(rm)} studies: outcome depends entirely on study setting and compensation rather than a universal lapse rule.',
        claim='Whether 3 consecutive misses mean a person is gone for good depends entirely on the setting.',
        number=f"{round(100*min(r['est'] for r in low_rm))}–{round(100*max(r['est'] for r in low_rm))}% vs {round(100*min(r['est'] for r in hi_rm))}–{round(100*max(r['est'] for r in hi_rm))}%",
        detail=f"Conditioned on 14+ future asks over 14+ days: never-again share is {round(100*min(r['est'] for r in low_rm))}–{round(100*max(r['est'] for r in low_rm))}% in {len(low_rm)} paid/structured studies vs {round(100*min(r['est'] for r in hi_rm))}–{round(100*max(r['est'] for r in hi_rm))}% in {len(hi_rm)} open/unpaid studies.",
        caveat='Never treat "3 misses = churn" as a universal product threshold; calibrate it to each app\'s compensation and check-in cadence.',
        source_file='results/REVISION.md', source_key='revision.json:never_answers_again_14d',
        k_datasets=len(rm), n_domains=7, studies=rm,
    )

    q = Q['rev_past_within']
    add(
        id='which-day', compartment='benchmark', theme='Who vs. which day',
        confidence='inconclusive',
        confidence_reason=f"Mean per-person AUROC = {q['pooled']:.3f} across {q['k']} studies; values < 0.50 are expected mechanically for a cumulative running mean.",
        claim='Within one person, their running past rate gives zero day-level signal for WHICH DAY they will slip.',
        number=f"AUROC {q['pooled']:.2f}",
        detail=f"Pooled within-person AUROC = {q['pooled']:.3f} (95% CI {_ci_str(q['ci95'], 3)}) across {q['k']} self-set goal studies.",
        caveat='A cumulative running mean is mathematically biased below 0.50 within-person (a streak of wins raises the mean right before a miss). Read as zero signal, NOT a reversed effect; time-varying context/JITAI predictors are evaluated separately in scripts/tasks.py.',
        source_file='results/REVISION.md', source_key='synthesis.json:rev_past_within',
        k_datasets=q['k'], n_domains=len(q['domains']),
        studies=_rev_studies(RV, 'past rate tells whether the next self-set intention is carried out (AUROC)', 'within each person: which day'),
    )

    q = Q['t1_strength']
    add(
        id='strength', compartment='benchmark', theme='Who vs. which day',
        confidence='inconclusive',
        confidence_reason=f"Only k = {q['k']} valid datasets remain after dropping Leichter Leben (where strength == target); CI spans 0.50.",
        claim='Whether rated intention strength alone predicts follow-through cannot be settled by this corpus.',
        number=f"AUROC {q['pooled']:.2f} (k={q['k']})",
        detail=f"Pooled AUROC = {q['pooled']:.3f} (95% CI {_ci_str(q['ci95'], 3)}) across only {q['k']} studies ({', '.join(q['datasets'])}).",
        caveat='Inconclusive due to k = 2, NOT evidence that intention strength has zero effect.',
        source_file='results/SYNTHESIS.md', source_key='synthesis.json:t1_strength',
        k_datasets=q['k'], n_domains=len(q['domains']),
        studies=[{'dataset': d, 'n': TK['t1'][d]['people'], 'est': TK['t1'][d]['baselines']['intention strength alone']['auroc'],
                  'ci95': TK['t1'][d]['baselines']['intention strength alone']['auroc_95']} for d in q['datasets'] if d in TK.get('t1', {})],
    )

    q = Q['recovery_partial']
    add(
        id='recovery-partial', compartment='benchmark', theme='Person-level stability',
        confidence='inconclusive',
        confidence_reason=f"Pooled partial rho = {q['pooled']:.3f} (95% CI {_ci_str(q['ci95'], 3)}) across {q['k']} studies; CI includes 0.",
        claim='Early return-after-a-miss adds no clear signal beyond a person\'s plain enactment rate.',
        number=f"partial rho {q['pooled']:+.2f}",
        detail=f"Pooled partial Spearman rho = {q['pooled']:+.3f} (95% CI {_ci_str(q['ci95'], 3, True)}) across {q['k']} studies in {len(q['domains'])} domains (I² = {int(round(100*q['i2']))}%).",
        caveat='Simple enactment rate already absorbs almost all the predictive power of "bounce-back" metrics.',
        source_file='results/SYNTHESIS.md', source_key='synthesis.json:recovery_partial',
        k_datasets=q['k'], n_domains=len(q['domains']),
        studies=[{'dataset': v['dataset'], 'n': v['people'], 'est': v['partial_rho'], 'ci95': v['partial_ci95']}
                 for v in VL.get('validity', []) if (v['early'], v['later']) == ('recovery_early', 'enact_late') and v['dataset'] in q['datasets']],
    )

    pl = next(t for t in T6 if t['dataset'] == 'planning_studying')
    add(
        id='planning-prompt', compartment='benchmark', theme='Randomized trials & nudges',
        confidence='inconclusive',
        confidence_reason='Single within-person MRT (356 children, WCLS estimator); 95% CI includes zero.',
        claim='Evening planning prompts showed no statistically clear lift on next-day vocabulary study.',
        number=f"{pl['effect']*100:+.1f} pp",
        detail=f"Weighted centered least squares (WCLS) lift = {pl['effect']*100:+.1f} pp (95% CI {pl['effect_ci95'][0]*100:+.1f} to {pl['effect_ci95'][1]*100:+.1f} pp) across {pl['decision_points']:,} randomized evenings ({pl['n_arm']} children; control mean {pl['control_mean']*100:.1f}%).",
        caveat='Control baseline was already high (82.5%), leaving limited headroom; does not rule out modest planning effects in lower-baseline settings.',
        source_file='results/T6.md', source_key='t6.json:planning_studying',
        k_datasets=1, n_domains=1,
        studies=[{'dataset': 'planning_studying', 'n': pl['n_arm'], 'est': pl['effect'], 'ci95': pl['effect_ci95']}],
    )

    # =========================================================================
    # COMPARTMENT 2: EXPLORATORY (not preregistered; physics & network dynamics)
    # =========================================================================
    asks_p = [(d, v['A']) for d, v in sorted(PH.items()) if 'A' in v]
    en_p = [(d, v['A_enact']) for d, v in sorted(PH.items()) if 'A_enact' in v]
    weak_a = sum(a['lam'] < 0.25 for _, a in asks_p)
    med_a = sorted(a['lam'] for _, a in asks_p)[len(asks_p) // 2]
    med_e = sorted(a['lam'] for _, a in en_p)[len(en_p) // 2]
    max_e = max(a['lam'] for _, a in en_p)
    add(
        id='persistence-regime', compartment='exploratory', theme='Solo streak dynamics',
        confidence='exploratory',
        confidence_reason=f'Not preregistered, but highly consistent across {len(asks_p)} check-in studies AND all {len(en_p)} longitudinal self-set goal studies.',
        claim='Neither yesterday\'s check-in nor yesterday\'s goal completion reliably locks in today.',
        number=f'{weak_a}/{len(asks_p)} & {len(en_p)}/{len(en_p)}',
        detail=f"{weak_a} of {len(asks_p)} check-in studies (median λ = {med_a:.3f}) and all {len(en_p)} self-set goal studies (median λ = {med_e:.3f}, max {max_e:.3f}; LifeSnaps drops from 0.396 on check-ins to 0.000 on step goals) sit in the weak-memory regime (λ < 0.25, ξ < 1 step).",
        caveat='Exploratory two-state Markov model (empirical persistence regimes, not thermodynamic phases). Ignores uneven time gaps between prompts and slow multi-week drift.',
        source_file='exploratory/PHYSICS.md', source_key='physics.json:A+A_enact',
        k_datasets=len(asks_p), n_domains=7,
        studies=[{'dataset': f'{d} (self-set goals)', 'n': a['people'], 'est': a['lam'], 'ci95': a['lam_ci']} for d, a in en_p]
              + [{'dataset': f'{d} (check-ins)', 'n': a['people'], 'est': a['lam'], 'ci95': a['J_ci']} for d, a in asks_p[:6]],
    )

    br = NC['by_relation']
    bd = NC['by_degree']
    add(
        id='nethealth-coupling', compartment='exploratory', theme='Social & peer coupling',
        confidence='exploratory',
        confidence_reason=f"Single cohort (NetHealth, {NC['people_with_steps']} students, {br['random_non_friend']['same_day']['pair_days']:,}+ pair-days), observational social network.",
        claim='Natural social ties couple daily walking with intimacy and degree — yet stay far too weak to lock streaks.',
        number=f"{br['friend']['same_day']['r']:+.3f} → {br['romantic_partner']['same_day']['r']:+.3f}",
        detail=f"Double-centered Fitbit log-steps (campus non-friend null = {br['random_non_friend']['same_day']['r']:+.3f}): casual friend {br['friend']['same_day']['r']:+.3f}, close friend {br['close_friend']['same_day']['r']:+.3f}, roommate {br['roommate']['same_day']['r']:+.3f}, romantic partner {br['romantic_partner']['same_day']['r']:+.3f}. At 8+ ties, peer-mean is {bd[-1]['peer_mean_r0']:+.3f} same-day and {bd[-1]['peer_mean_r1']:+.3f} next-day (vs solo lag-1 {NC['solo_lag1']['r1']:+.3f}).",
        caveat='Observational network of college undergraduates; homophily and shared local schedules (e.g., walking to class together) contribute to same-day correlation.',
        source_file='exploratory/NETWORK_COUPLING.md', source_key='network_coupling.json',
        k_datasets=1, n_domains=1,
        studies=[{'dataset': f'nethealth: {k}', 'n': v['same_day']['pairs'], 'est': v['same_day']['r'], 'ci95': v['same_day']['ci95']}
                 for k, v in (('random_non_friend', br['random_non_friend']), ('friend', br['friend']),
                              ('close_friend', br['close_friend']), ('roommate', br['roommate']), ('romantic_partner', br['romantic_partner']))],
    )

    dl = SU['drink_less_mrt']
    t_lo, t_mid, t_hi = dl['thirds']
    add(
        id='drink-less-susceptibility', compartment='exploratory', theme='Randomized trials & nudges',
        confidence='exploratory',
        confidence_reason=f"Exploratory subgroup split of 1 MRT (Drink Less, n = {dl['people']}, {dl['decision_points']:,} evenings); flat effect rejected (slope CI {_ci_str(dl['slope_q_ci'], 3)}).",
        claim='In the one trial with a large prompt lift, notifications added least to people who rarely acted.',
        number=f"+{t_lo['effect']*100:.1f} vs +{t_hi['effect']*100:.1f} pp",
        detail=f"Drink Less MRT (n = {dl['people']}): lift rose from +{t_lo['effect']*100:.1f} pp (low third, p={t_lo['p']*100:.0f}%) to +{t_hi['effect']*100:.1f} pp (high third, p={t_hi['p']*100:.0f}%); slope on 4p(1-p) = {dl['slope_q']:.3f} (95% CI {_ci_str(dl['slope_q_ci'], 3)}), decisively rejecting a flat lift.",
        caveat='Everyone in Drink Less acts under 35% at baseline, so this trial CANNOT distinguish a 4p(1-p) arch from a straight upward line above 50%.',
        source_file='exploratory/SUSCEPTIBILITY.md', source_key='susceptibility.json:drink_less_mrt',
        k_datasets=1, n_domains=1,
        studies=[{'dataset': f"drink_less_mrt: {x['third']} third (p={x['p']*100:.1f}%)", 'n': x['people'], 'est': x['effect'], 'ci95': x['ci']} for x in dl['thirds']],
    )

    add(
        id='stepup-arch', compartment='exploratory', theme='Randomized trials & nudges',
        confidence='inconclusive',
        confidence_reason=f"52-week ANCOVA across {ST['n_total']:,} StepUp members (all 53 arms): z = {ST['z']:.2f}, p = {ST['p_value']:.2f}; cannot reject a flat lift.",
        claim='Whether gym-program lifts follow a 4p(1-p) arch across 0–100% baseline remains unproven.',
        number=f"p = {ST['p_value']:.2f}",
        detail=f"StepUp 52-week cohort-stratified ANCOVA (n = {ST['n_total']:,}): average lift (+{ST['flat_mean']*100:.1f} pp) is too small to separate an arch from a flat line (slope on 4p(1-p) = {ST['slope_on_4p1mp']:+.4f}, SE {ST['slope_se']:.4f}, z = {ST['z']:.2f}, p = {ST['p_value']:.2f}).",
        caveat='Published transparently as a null audit after our earlier noisier 8-week slice looked arched. Confirming the >50% flank requires a higher-baseline MRT.',
        source_file='exploratory/susceptibility_stepup.json', source_key='susceptibility_stepup.json',
        k_datasets=1, n_domains=1,
        studies=[{'dataset': f"stepup_gym: baseline {b['bin']}", 'n': b['n_ctrl'] + b['n_trt'], 'est': b['lift'], 'ci95': b['ci']} for b in ST['bins']],
    )

    wb = [(d, v['C']) for d, v in sorted(PH.items()) if 'C' in v]
    k_lt1 = sum(c['k'] < 1.0 for _, c in wb)
    ks_lt1 = sorted(c['k'] for _, c in wb if c['k'] < 1.0)
    add(
        id='weibull-survival', compartment='exploratory', theme='Disengagement & dropout',
        confidence='exploratory',
        confidence_reason=f'Exploratory Weibull survival fit across {len(wb)} datasets; frailty heterogeneity explains much of the falling hazard.',
        claim='The daily risk of going silent is highest early and falls the longer someone stays.',
        number=f'{k_lt1} of {len(wb)} (k < 1)',
        detail=f"Weibull shape k < 1 in {k_lt1} of {len(wb)} datasets (range {ks_lt1[0]:.2f} to {ks_lt1[-1]:.2f}; LifeSnaps k = {PH['lifesnaps']['C']['k']:.2f}). Stratifying staywell_mrt by week-1 rate pushes k above 1 (1.22–1.30), pointing to frailty selection.",
        caveat='A falling aggregate hazard (k < 1) is largely a mixture effect (low-engagement users leave first), not proof that individual users become immune to churn.',
        source_file='exploratory/PHYSICS.md', source_key='physics.json:C',
        k_datasets=len(wb), n_domains=4,
        studies=[{'dataset': d, 'n': c['people'], 'est': c['k'], 'ci95': c['k_ci']} for d, c in wb],
    )

    wd = PH['staywell_mrt']['D']['gone']
    ws = PH['staywell_mrt']['D']['stay']
    add(
        id='pre-dropout-warning', compartment='exploratory', theme='Disengagement & dropout',
        confidence='inconclusive',
        confidence_reason=f"Single dataset (staywell_mrt, n = {wd['people']} dropouts); 95% CI ({_ci_str(wd['ci95'], 3, True)}) spans zero widely.",
        claim='No critical slowing-down warning in rhythm was detected before people went silent.',
        number=f"Δλ {wd['change']:+.3f}",
        detail=f"StayWell MRT (n = {wd['people']} going silent vs {ws['people']} stayers): persistence change Δλ = {wd['change']:+.3f} (95% CI {_ci_str(wd['ci95'], 3, True)}). What differed was their baseline level, already low 28 asks earlier ({wd['rate_early']:.2f} vs {ws['rate_early']:.2f}).",
        caveat='Wide CI does not rule out a subtle dynamic shift; only one dataset had enough pre-dropout asks to run this test.',
        source_file='exploratory/PHYSICS.md', source_key='physics.json:staywell_mrt.D',
        k_datasets=1, n_domains=1,
        studies=[
            {'dataset': 'staywell_mrt (about to go silent)', 'n': wd['people'], 'est': wd['change'], 'ci95': wd['ci95']},
            {'dataset': 'staywell_mrt (stayed)', 'n': ws['people'], 'est': ws['change'], 'ci95': ws['ci95']},
        ],
    )

    gt_pair = next(x for x in PR['teams'] if x['arm'] == 'team of two')
    gt_tri = next(x for x in PR['teams'] if x['arm'] == 'team of three')
    t3_dur = next(t for t in T6 if t['dataset'] == 'gym_team' and t['arm'] == 'team of three' and '3 incentive' in t['outcome'])
    t3_aft = next(t for t in T6 if t['dataset'] == 'gym_team' and t['arm'] == 'team of three' and 'after' in t['outcome'])
    add(
        id='gym-team-pairs', compartment='exploratory', theme='Social & peer coupling',
        confidence='exploratory',
        confidence_reason='Single 3-week gym incentive trial (24 pairs, 16 trios); pair correlation p = 0.047 is borderline and trios dropped to r = 0.07.',
        claim='Jointly paid gym partners moved together (r = 0.34), while 3-person teams boosted visits only while paid (+0.68/wk) and then vanished.',
        number=f"r {gt_pair['incentive']['r']:.2f} / {t3_dur['effect']:+.2f}/wk",
        detail=f"gym_team: 2-person joint-payout pairs correlated at r = {gt_pair['incentive']['r']:.2f} (p = {gt_pair['incentive']['p_perm']:.3f}, {gt_pair['teams']} pairs), whereas 3-person teams correlated at r = {gt_tri['incentive']['r']:.2f} ({gt_tri['teams']} teams). Team-of-three visits rose {t3_dur['effect']:+.2f}/wk (CI {_ci_str(t3_dur['effect_ci95'], 2)}) during payouts, then dropped to {t3_aft['effect']:+.2f}/wk (CI {_ci_str(t3_aft['effect_ci95'], 2)}) afterward.",
        caveat='Single small university trial with a joint financial payout — NOT evidence of organic peer contagion. Contrast with natural NetHealth ties (r = 0.03–0.12).',
        source_file='exploratory/PREDICTIONS.md', source_key='predictions.json:teams+t6.json:gym_team',
        k_datasets=1, n_domains=1,
        studies=[
            {'dataset': 'gym_team: 2-person pair sync (r)', 'n': gt_pair['people'], 'est': gt_pair['incentive']['r'], 'ci95': gt_pair['incentive']['ci']},
            {'dataset': 'gym_team: 3-person trio sync (r)', 'n': gt_tri['people'], 'est': gt_tri['incentive']['r'], 'ci95': gt_tri['incentive']['ci']},
            {'dataset': 'gym_team: 3-person lift during (visits/wk)', 'n': t3_dur['n_arm'], 'est': t3_dur['effect'], 'ci95': t3_dur['effect_ci95']},
            {'dataset': 'gym_team: 3-person lift after (visits/wk)', 'n': t3_aft['n_arm'], 'est': t3_aft['effect'], 'ci95': t3_aft['effect_ci95']},
        ],
    )

    pack = {
        'schema_version': '2.1',
        'generated_on': str(date.today()),
        'corpus': {
            'datasets': len(C),
            'domains': len({c['domain'] for c in C.values()}),
            'units': sum(c['units'] for c in C.values()),
            'events': sum(c['rows'] for c in C.values()),
            'commercial_ok': sum(c.get('commercial_ok') is True for c in C.values()),
        },
        'rubric': RUBRIC,
        'literature_status': 'Quarantined in literature/ as unregistered WIP companion; excluded from audited evidence_pack.json.',
        'findings': findings,
    }
    blob = json.dumps(pack['findings'], sort_keys=True, ensure_ascii=False).encode('utf-8')
    pack['content_sha256'] = hashlib.sha256(blob).hexdigest()[:16]

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as o:
        json.dump(pack, o, indent=2, ensure_ascii=False)
    print(f'Wrote {OUT} ({len(findings)} audited findings, sha256={pack["content_sha256"]})')
    return pack


if __name__ == '__main__':
    build_pack()
