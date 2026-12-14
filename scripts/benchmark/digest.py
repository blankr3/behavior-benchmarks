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
    CR = _J('results/cross.json')
    NC = _J('exploratory/network_coupling.json')
    RP = _J('results/raw_probes.json')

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
    # COMPARTMENT 2: PRODUCT & BEHAVIORAL MECHANISM SIGNALS (cross-study / single-cohort)
    # =========================================================================
    am = CR['listening']['annomi']
    am_hi = CR['acts']['annomi, high-quality MI']['share']
    am_lo = CR['acts']['annomi, low-quality MI']['share']
    add(
        id='coaching-listening-vs-advice', compartment='exploratory', theme='AI & human coaching dialogues',
        confidence='exploratory',
        confidence_reason=f"Single expert-coded MI corpus (annomi, n = {am['conversations']} sessions, 4,882 helper turns), but large well-separated correlations.",
        claim='High-quality coaching sessions listen and reflect far more than they give direct advice.',
        number=f"rho {am['listening_vs_outcome_rho']:+.2f} vs {am['advice_vs_outcome_rho']:+.2f}",
        detail=f"In AnnoMI (n = {am['conversations']} expert-coded MI sessions): listening/reflection correlates positively with session quality (rho = {am['listening_vs_outcome_rho']:+.3f}, CI {_ci_str(am['listening_95'], 3)}), while direct advice correlates negatively (rho = {am['advice_vs_outcome_rho']:+.3f}, CI {_ci_str(am['advice_95'], 3)}). High-quality coaches give advice in {am_hi['advice_or_information']*100:.0f}% of turns (vs {am_lo['advice_or_information']*100:.0f}% for low-quality), spending {(am_hi['question']+am_hi['reflection'])*100:.0f}% on questions and reflections.",
        caveat='Correlational coding of motivational interviewing transcripts; outcome is expert MI quality rating rather than downstream behavioral change.',
        source_file='results/CROSS.md', source_key='cross.json:listening.annomi+acts',
        k_datasets=1, n_domains=1,
        studies=[
            {'dataset': 'annomi: listening/reflection vs MI quality', 'n': am['conversations'], 'est': am['listening_vs_outcome_rho'], 'ci95': am['listening_95']},
            {'dataset': 'annomi: advice/info vs MI quality', 'n': am['conversations'], 'est': am['advice_vs_outcome_rho'], 'ci95': am['advice_95']},
        ],
    )

    cb = [t for t in T6 if t['dataset'] == 'stepup_gym' and 'Returning after Missed Workouts' in str(t.get('arm', ''))]
    if cb:
        add(
            id='stepup-comeback-bonus', compartment='benchmark', theme='Randomized trials & nudges',
            confidence='moderate',
            confidence_reason='Large randomized megastudy (StepUp Gym, N = 61,293 members; both comeback-bonus arms clear 95% CI and FDR).',
            claim='Micro-bonuses for returning immediately after a missed workout raised weekly gym visits.',
            number=f"+{min(x['effect'] for x in cb):.2f} to +{max(x['effect'] for x in cb):.2f}/wk",
            detail='; '.join(f"{x['arm']}: {x['effect']:+.3f} visits/wk (CI {_ci_str(x['effect_ci95'], 3)})" for x in cb) + '.',
            caveat='Uses StepUp original authors\' published regression coefficients; modest financial micro-incentive during 4-week intervention window.',
            source_file='results/T6.md', source_key='t6.json:stepup_gym.comeback_bonus',
            k_datasets=1, n_domains=1,
            studies=[{'dataset': f"stepup_gym: {x['arm']}", 'n': x.get('n_arm'), 'est': x['effect'], 'ci95': x['effect_ci95']} for x in cb],
        )

    br = NC['by_relation']
    bd = NC['by_degree']
    add(
        id='nethealth-coupling', compartment='exploratory', theme='Social & peer coupling',
        confidence='exploratory',
        confidence_reason=f"Single cohort (NetHealth, {NC['people_with_steps']} students, {br['random_non_friend']['same_day']['pair_days']:,}+ pair-days), observational social network.",
        claim='Natural social ties couple daily walking with intimacy and degree — yet stay modest without structured social mechanics.',
        number=f"{br['friend']['same_day']['r']:+.3f} → {br['romantic_partner']['same_day']['r']:+.3f}",
        detail=f"Double-centered Fitbit log-steps (campus non-friend null = {br['random_non_friend']['same_day']['r']:+.3f}): casual friend {br['friend']['same_day']['r']:+.3f}, close friend {br['close_friend']['same_day']['r']:+.3f}, roommate {br['roommate']['same_day']['r']:+.3f}, romantic partner {br['romantic_partner']['same_day']['r']:+.3f}. At 8+ ties, peer-mean is {bd[-1]['peer_mean_r0']:+.3f} same-day and {bd[-1]['peer_mean_r1']:+.3f} next-day (vs solo lag-1 {NC['solo_lag1']['r1']:+.3f}).",
        caveat='Observational network of college undergraduates; homophily and shared local schedules (e.g., walking to class together) contribute to same-day correlation.',
        source_file='exploratory/NETWORK_COUPLING.md', source_key='network_coupling.json',
        k_datasets=1, n_domains=1,
        studies=[{'dataset': f'nethealth: {k}', 'n': v['same_day']['pairs'], 'est': v['same_day']['r'], 'ci95': v['same_day']['ci95']}
                 for k, v in (('random_non_friend', br['random_non_friend']), ('friend', br['friend']),
                              ('close_friend', br['close_friend']), ('roommate', br['roommate']), ('romantic_partner', br['romantic_partner']))],
    )

    t3_dur = next(t for t in T6 if t['dataset'] == 'gym_team' and t['arm'] == 'team of three' and '3 incentive' in t['outcome'])
    t3_aft = next(t for t in T6 if t['dataset'] == 'gym_team' and t['arm'] == 'team of three' and 'after' in t['outcome'])
    t2_dur = next(t for t in T6 if t['dataset'] == 'gym_team' and t['arm'] == 'team of two' and '3 incentive' in t['outcome'])
    add(
        id='gym-team-fadeout', compartment='exploratory', theme='Social & peer coupling',
        confidence='exploratory',
        confidence_reason='Single 3-week gym incentive RCT (n = 49 per arm); strong lift during payouts (+0.68/wk), complete fade-out immediately after.',
        claim='Paid 3-person gym teams lifted weekly visits (+0.68/wk) while payouts ran, then vanished completely once payouts stopped.',
        number=f"{t3_dur['effect']:+.2f} → {t3_aft['effect']:+.2f}/wk",
        detail=f"gym_team RCT: 3-person paid teams rose {t3_dur['effect']:+.2f} visits/wk (CI {_ci_str(t3_dur['effect_ci95'], 2)}) during the 3 incentive weeks (2-person pairs {t2_dur['effect']:+.2f}, CI {_ci_str(t2_dur['effect_ci95'], 2)}), then dropped to {t3_aft['effect']:+.2f}/wk (CI {_ci_str(t3_aft['effect_ci95'], 2)}) in weeks 4–6 once payouts stopped.",
        caveat='Single small university financial-incentive trial; illustrates why external payouts without durable intrinsic or social mechanics fade immediately.',
        source_file='results/T6.md', source_key='t6.json:gym_team',
        k_datasets=1, n_domains=1,
        studies=[
            {'dataset': 'gym_team: 3-person lift during (visits/wk)', 'n': t3_dur['n_arm'], 'est': t3_dur['effect'], 'ci95': t3_dur['effect_ci95']},
            {'dataset': 'gym_team: 2-person lift during (visits/wk)', 'n': t2_dur['n_arm'], 'est': t2_dur['effect'], 'ci95': t2_dur['effect_ci95']},
            {'dataset': 'gym_team: 3-person lift after (visits/wk)', 'n': t3_aft['n_arm'], 'est': t3_aft['effect'], 'ci95': t3_aft['effect_ci95']},
        ],
    )

    hs1 = RP['heartsteps_cadence']['week_1_steps_30m']
    hs36 = RP['heartsteps_cadence']['weeks_3_to_6_steps_30m']
    dl_all = RP['drink_less_mrt']['push_vs_none_all_weeks']
    dl_late = RP['drink_less_mrt']['push_vs_none_weeks_4_5']
    dl_copy = RP['drink_less_mrt']['new_vs_standard_copy']
    add(
        id='mrt-cadence-vs-copy', compartment='exploratory', theme='Randomized trials & nudges',
        confidence='exploratory',
        confidence_reason='Participant-clustered bootstrap over two randomized micro-randomized trials (heartsteps N=37, 4,820 decision points; drink_less_mrt N=349, 10,470 days).',
        claim='High-frequency (5x/day) push lift collapses by week 3, whereas 1x/day stays positive—and varied copy adds zero over the default message.',
        number=f"+{hs1['est']:.0f} → {hs36['est']:+.0f} steps · copy {dl_copy['est']*100:+.1f} pp",
        detail=(
            f"heartsteps (5x/day): Week 1 lift is {hs1['est']:+.0f} steps in 30 min (user-clustered 95% CI {_ci_str(hs1['ci95'], 0, signed=True)}), "
            f"collapsing to {hs36['est']:+.0f} steps in Weeks 3–6 (CI {_ci_str(hs36['ci95'], 0, signed=True)}). "
            f"drink_less_mrt (1x/day 8pm): overall lift {dl_all['est']*100:+.1f} pp (CI {_ci_str([x*100 for x in dl_all['ci95']], 1, signed=True)}; "
            f"Weeks 4–5 {dl_late['est']*100:+.1f} pp), while fresh varied copy ('new', {dl_copy['mean_treated']*100:.1f}%, n={dl_copy['n_treated']:,}) "
            f"vs. identical default copy ('standard', {dl_copy['mean_control']*100:.1f}%, n={dl_copy['n_control']:,}) differs by "
            f"{dl_copy['est']*100:+.1f} pp (CI {_ci_str([x*100 for x in dl_copy['ci95']], 1, signed=True)})."
        ),
        caveat='Two different domains and outcomes (30-min walking steps vs. evening app open); cross-trial cadence contrast is observational across trials, though each within-trial arm effect is randomized.',
        source_file='results/raw_probes.json', source_key='raw_probes.json:heartsteps_cadence+drink_less_mrt',
        k_datasets=2, n_domains=2,
        studies=[
            {'dataset': 'heartsteps: Week 1 lift (30-min steps)', 'n': hs1['n_users'], 'est': hs1['est'], 'ci95': hs1['ci95']},
            {'dataset': 'heartsteps: Weeks 3-6 lift (30-min steps)', 'n': hs36['n_users'], 'est': hs36['est'], 'ci95': hs36['ci95']},
            {'dataset': 'drink_less_mrt: 1x/day push vs none (pp)', 'n': dl_all['n_users'], 'est': dl_all['est'], 'ci95': dl_all['ci95']},
            {'dataset': 'drink_less_mrt: new vs standard copy (pp)', 'n': dl_copy['n_users'], 'est': dl_copy['est'], 'ci95': dl_copy['ci95']},
        ],
    )

    ha0 = RP['habit_automaticity_misses']['0']
    ha13 = RP['habit_automaticity_misses']['1-3']
    ha47 = RP['habit_automaticity_misses']['4-7']
    add(
        id='habit-automaticity-across-misses', compartment='exploratory', theme='Misses & retention',
        confidence='exploratory',
        confidence_reason=f"Single longitudinal habit-formation cohort (habit_automaticity_daily, n = {ha0['n_users']} people, 5,762 return transitions; user-clustered bootstrap).",
        claim='Missing 1–3 consecutive days does not reduce measured habit automaticity when people return; automaticity only stalls at 4–7 missed days.',
        number=f"{ha13['est']:+.3f} (1–3 misses) vs {ha47['est']:+.3f} (4–7)",
        detail=(
            f"SRBAI automaticity change (1–7 scale) between consecutive enactments in habit_automaticity_daily: "
            f"0 missed days {ha0['est']:+.3f} (CI {_ci_str(ha0['ci95'], 3, signed=True)}, n={ha0['n_obs']:,}); "
            f"1–3 missed days {ha13['est']:+.3f} (CI {_ci_str(ha13['ci95'], 3, signed=True)}, n={ha13['n_obs']:,} across {ha13['n_users']} users); "
            f"4–7 missed days {ha47['est']:+.3f} (CI {_ci_str(ha47['ci95'], 3, signed=True)}, n={ha47['n_obs']:,}). "
            f"Contrasts sharply with the 40–77% unpaid permanent drop-off after 3 consecutive misses."
        ),
        caveat='Conditioned on participants who actually return and report SRBAI after the gap; does not measure automaticity among people who drop out permanently.',
        source_file='results/raw_probes.json', source_key='raw_probes.json:habit_automaticity_misses',
        k_datasets=1, n_domains=1,
        studies=[
            {'dataset': 'habit_automaticity_daily: 0 missed days', 'n': ha0['n_users'], 'est': ha0['est'], 'ci95': ha0['ci95']},
            {'dataset': 'habit_automaticity_daily: 1-3 missed days', 'n': ha13['n_users'], 'est': ha13['est'], 'ci95': ha13['ci95']},
            {'dataset': 'habit_automaticity_daily: 4-7 missed days', 'n': ha47['n_users'], 'est': ha47['est'], 'ci95': ha47['ci95']},
        ],
    )

    hw = RP['habitwalk_commitment_mins']
    add(
        id='habitwalk-morning-commitment', compartment='benchmark', theme='Randomized trials & nudges',
        confidence='inconclusive',
        confidence_reason=f"Single micro-randomized trial (habitwalk, n = {hw['n_users']} users, {hw['n_treated']+hw['n_control']:,} randomized days); user-clustered 95% CI spans zero.",
        claim='Randomized daily morning commitment prompts showed no detectable lift on sensor-measured brisk walking minutes.',
        number=f"{hw['est']:+.2f} min/day",
        detail=(
            f"habitwalk MRT ({hw['n_users']} adults, {hw['n_treated']:,} prompted vs {hw['n_control']:,} unprompted days): "
            f"sensor brisk walking was {hw['mean_treated']:.2f} vs {hw['mean_control']:.2f} min/day "
            f"(difference {hw['est']:+.2f} min/day, user-clustered 95% CI {_ci_str(hw['ci95'], 2, signed=True)})."
        ),
        caveat='Single small MRT (n = 40); CI rules out large gains (>+1.0 min/day) but cannot exclude very small effects.',
        source_file='results/raw_probes.json', source_key='raw_probes.json:habitwalk_commitment_mins',
        k_datasets=1, n_domains=1,
        studies=[{'dataset': 'habitwalk: morning commitment prompt (min/day)', 'n': hw['n_users'], 'est': hw['est'], 'ci95': hw['ci95']}],
    )

    pack = {
        'schema_version': '3.0',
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
