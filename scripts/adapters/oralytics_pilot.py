"""Oralytics pilot (phase 1): 9 people, ~35 days, 2 decision points a day; an online RL algorithm chose whether to send an
engagement prompt (action, with its selection probability) and a sensor toothbrush measured brushing in the window after."""
import collections, csv, os, urllib.request
from datetime import datetime
from schema import ev

DS, DOMAIN = 'oralytics_pilot', 'oral health'
SHA = '932e35500075d03e567616714e8840ef044f6185'  # main on 2024-06-21; pinned so the data cannot change under us
BASE = f'https://raw.githubusercontent.com/StatisticalReinforcementLearningLab/oralytics_pilot_data/{SHA}/'
FILES = ('oralytics_pilot_data.csv', 'naming_convention.md', 'README.md', 'LICENSE')

META = {'name': DS, 'title': 'Oralytics pilot: RL-chosen engagement prompts and sensor-measured toothbrushing',
        'domain': DOMAIN, 'url': 'https://github.com/StatisticalReinforcementLearningLab/oralytics_pilot_data',
        'citation': ('Nahum-Shani I, Greer ZM, Trella AL, Zhang KW, Carpenter SM, Ruenger D, Elashoff D, Murphy SA, Shetty V. Optimizing an '
                     'adaptive digital oral health intervention for promoting oral self-care behaviors: Micro-randomized trial protocol. '
                     'Contemporary Clinical Trials 139, 107464 (2024). Trella AL et al. Oralytics Reinforcement Learning Algorithm. arXiv:2406.13127 (2024).'),
        'license': 'GPL-3.0 (repository license; the data file is in the repository, no separate data license)', 'redistribute': False,
        'access': f'open download (GitHub, pinned to commit {SHA[:12]})', 'people': 9,
        'design': 'micro-randomized trial with an online RL policy (pilot, phase 1 of NCT05624489)',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': True, 'measure': False, 'turn': False},
        'notes': ('Each row of the source is a decision point (user_decision_t 0..~88; 69-89 per person; one person misses one). '
                  'Decision points are the person\'s own morning and evening brushing times (state_tod 0 = morning, 1 = evening); '
                  't = days since the date of the person\'s first decision point + clock time of decision_time / 24. '
                  'prompt.prompted = action (engagement message sent), p_prompt = prob, the RL policy\'s probability of sending '
                  '(0.20-0.76, clipped Thompson sampling; it depends on the state, so the centered estimator must use it per row). '
                  'behavior oral_health.brushing_quality, window "brushing window after the decision point" = quality: brushing seconds '
                  '(duration minus time brushed with too much pressure, per the reward-design paper), stated as truncated at 180, but 10 of '
                  '707 values are 184-283 (kept as given); 0 = no brushing recorded (278 of 707). before = quality at the person\'s previous '
                  'decision point (the window before), None at the first and after a missing one. A daily row (window "day") sums both windows when both exist. '
                  'Algorithm state is kept on the opportunity row: b_bar / a_bar (normalized 7-day exponential averages of brushing and of '
                  'prompts), app_engage_prior_day (app opened the day before). No self-report is collected, so there are no report rows. '
                  'License: the GitHub repository is GPL-3.0, a software license; it does not clearly grant data redistribution, so '
                  'redistribute is False.')}
TAXONOMY = {'behaviors': {'oral_health.brushing_quality': 'seconds of toothbrushing in a brushing window, minus time at too much pressure (sensor toothbrush; Oralytics caps it at 180)'},
            'constructs': {}, 'crosswalk': {}}

def fetch(raw):
    for f in FILES:
        p = os.path.join(raw, f)
        if not os.path.exists(p):
            urllib.request.urlretrieve(BASE + f, p + '.part'); os.replace(p + '.part', p)

def build(raw):
    by = collections.defaultdict(list)
    with open(os.path.join(raw, 'oralytics_pilot_data.csv'), newline='') as f:
        for r in csv.DictReader(f): by[r['user_id'].split('@')[0]].append(r)
    rows = []
    for u, rs in by.items():
        rs.sort(key=lambda r: int(r['user_decision_t']))
        d0 = datetime.strptime(rs[0]['decision_time'], '%Y-%m-%d %H:%M:%S').date()
        prev, day_q = (None, None), collections.defaultdict(dict)
        for r in rs:
            dt = datetime.strptime(r['decision_time'], '%Y-%m-%d %H:%M:%S')
            day = (dt.date() - d0).days
            t = round(day + (dt.hour + dt.minute / 60) / 24, 4)
            seq, q, tod = int(r['user_decision_t']), float(r['quality']), int(float(r['state_tod']))
            rows.append(ev(DS, DOMAIN, u, t, seq, 'opportunity', available=True, planned=False, time_of_day='evening' if tod else 'morning',
                           b_bar=round(float(r['state_b_bar']), 4), a_bar=round(float(r['state_a_bar']), 4),
                           app_engage_prior_day=int(float(r['state_app_engage']))))
            rows.append(ev(DS, DOMAIN, u, t, seq, 'prompt', prompted=r['action'] == '1', p_prompt=round(float(r['prob']), 4),
                           content='engagement message' if r['action'] == '1' else None, policy='online RL (Thompson sampling)'))
            rows.append(ev(DS, DOMAIN, u, t, seq, 'behavior', behavior='oral_health.brushing_quality', value=q, before=prev[1] if prev[0] == seq - 1 else None,
                           unit_of_measure='seconds (quality)', source='sensor',
                           window=f'brushing window after the decision point ({"evening" if tod else "morning"})'))
            prev = (seq, q); day_q[day][tod] = q
        for day, w in sorted(day_q.items()):
            if len(w) == 2:
                rows.append(ev(DS, DOMAIN, u, day, 10 ** 6 + day, 'behavior', behavior='oral_health.brushing_quality', value=w[0] + w[1],
                               unit_of_measure='seconds (quality, morning + evening)', source='sensor', window='day'))
    return rows
