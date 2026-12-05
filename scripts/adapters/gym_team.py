"""Gym team-incentive experiment (West Chester University): weekly gym visits before, during and after individual vs team incentives."""
import csv, os, urllib.request
from schema import ev

# Arm per colour, from the arm flags in the file (Individuals/Partners/Trios/Community, exp1/exp2).
ARMS = {'red': 'individual incentive', 'yellow': 'team of two', 'aqua': 'team of three', 'grey': 'community group', 'green': 'control'}

META = {'name': 'gym_team', 'title': 'Gym Use Behavioral Economics Experiment: team-based incentives and gym visits',
        'domain': 'physical activity', 'url': 'https://doi.org/10.5281/zenodo.18866086',
        'citation': 'Condliffe S, Isgin E, Saboe M. Gym Use Behavioral Economics Experiment. Zenodo (2026), 10.5281/zenodo.18866086.',
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download', 'people': 389,
        'design': 'RCT (two field experiments, randomized incentive arms)',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': True, 'measure': False, 'turn': False},
        'notes': ('Undergraduates; weekly gym visits for 3 weeks before (prewk1-3), 3 incentive weeks (week1-3) and 3 weeks after (week4-6). '
                  'Dates are not in the file: t assumes the 9 weeks are back to back (prewk1 = day 0, week1 = day 21). '
                  'expvisits/postvisits/previsits are the means of week1-3/week4-6/prewk1-3 (checked on every row): measured visits, not '
                  'expected visits, so there are no intention rows. Arms by colour from the flags in the file: red individual incentive, yellow '
                  'teams of two, aqua teams of three (experiment 1), grey community group (experiment 2), green control (flagged in both). '
                  'blue, orange and purple (144 people) carry no arm or experiment flag; the record describes 245 participants in two experiments '
                  '(= the 245 flagged rows), so these three colours are undocumented, kept with arm = colour. p_prompt is None: assignment '
                  'probabilities are not documented. No person ID in the file: unit = row number. team = team code for team arms.')}
TAXONOMY = {'behaviors': {'physical_activity.gym_visits': 'gym visits in the window (gym check-in records)'}, 'constructs': {}, 'crosswalk': {}}

URL = 'https://zenodo.org/api/records/18866086/files/fitness_clean_deid.csv/content'

def fetch(raw):
    p = os.path.join(raw, 'fitness_clean_deid.csv')
    if not os.path.exists(p):
        urllib.request.urlretrieve(URL, p + '.part'); os.replace(p + '.part', p)

def build(raw):
    rows = []
    for i, r in enumerate(csv.DictReader(open(os.path.join(raw, 'fitness_clean_deid.csv'), newline=''))):
        u, colour = f'{i:03d}', r['group_str']
        weeks = [(f'prewk{k}', (k - 1) * 7, 'before') for k in (1, 2, 3)] + [(f'week{k}', 21 + (k - 1) * 7, 'incentive' if k <= 3 else 'after') for k in range(1, 7)]
        team = r['groupcode'] if r['groupcode'] not in ('', '0') else None
        rows.append(ev('gym_team', 'physical activity', u, 21, 0, 'prompt', prompted=colour != 'green', p_prompt=None, arm=ARMS.get(colour, colour),
                       colour=colour, experiment=1 if r['exp1'] == '1' and r['exp2'] != '1' else 2 if r['exp2'] == '1' and r['exp1'] != '1' else 'both' if r['exp1'] == '1' else None,
                       team=team, content='incentive for gym visits during weeks 1-3'))
        for col, t, phase in weeks:
            if r[col] != '':
                rows.append(ev('gym_team', 'physical activity', u, t, 1, 'behavior', behavior='physical_activity.gym_visits', value=int(float(r[col])),
                               unit_of_measure='visits', source='log', window='week', phase=phase))
    return rows
