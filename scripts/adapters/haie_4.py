"""4HAIE (Healthy Aging in Industrial Environment), Program 4: daily Fitbit steps and daily life satisfaction in four 14-day bursts."""
import csv, os, urllib.request
from datetime import date
from schema import ev

META = {'name': 'haie_4', 'title': '4HAIE: physical activity and life satisfaction in four 14-day bursts over a year',
        'domain': 'physical activity', 'url': 'https://doi.org/10.5281/zenodo.20829133',
        'citation': 'Physical Activity and Life Satisfaction Data from the 4HAIE Study for Modelling Nonlinear Dynamics. Zenodo, 10.5281/zenodo.20829133.',
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download', 'people': 1264,
        'design': 'observational: repeated measurement bursts (Fitbit + daily survey)',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': False, 'measure': True, 'turn': False},
        'notes': ('Adults 18-66 in two Czech regions (runners and inactive people), 2019-2022; four 14-day bursts about 4 months apart, so a person\'s '
                  't has gaps of months. Steps are counted in waking hours only; wear_minutes on each row is that day\'s Fitbit wear time. '
                  'The file holds complete cases only (a day appears only when both steps and the 2-item life-satisfaction slider exist), '
                  'so survey answer rates cannot be studied here and no report rows are emitted. burst = measurement burst 1-4. '
                  'The companion EMA-affect record (Zenodo 23670852) was not merged: its participant IDs are new pseudonyms with no mapping '
                  'to these IDs and it has no dates.')}
TAXONOMY = {'behaviors': {}, 'constructs': {'life_satisfaction': 'how satisfied the person is with their life (SWLS-type items)'}, 'crosswalk': {}}

Z = 'https://zenodo.org/api/records/20829133/files/{}/content'
FILES = ('4HAIE_study_data.csv', '4HAIE_study_codebook.xlsx')

def fetch(raw):
    for f in FILES:
        p = os.path.join(raw, f)
        if not os.path.exists(p):
            urllib.request.urlretrieve(Z.format(f), p + '.part'); os.replace(p + '.part', p)

def build(raw):
    rows, data = [], list(csv.DictReader(open(os.path.join(raw, '4HAIE_study_data.csv'), newline='')))
    first = {}
    for r in data:
        d = date.fromisoformat(r['date']); first[r['id']] = min(first.get(r['id'], d), d)
    for r in data:
        u, t, burst = r['id'], (date.fromisoformat(r['date']) - first[r['id']]).days, int(r['burst_number'])
        rows.append(ev('haie_4', 'physical activity', u, t, 0, 'behavior', behavior='physical_activity.steps', value=int(float(r['steps_wake_daysum'])),
                       unit_of_measure='steps', source='sensor', window='waking hours of the day', wear_minutes=int(float(r['weartime_day_steps'])), burst=burst))
        rows.append(ev('haie_4', 'physical activity', u, t, 1, 'measure', construct='life_satisfaction',
                       instrument='2 daily slider items adapted from SWLS ("close to my ideal", "satisfied with my life"), mean', value=float(r['qol']),
                       range=[0, 100], items=[float(r['qol_1']), float(r['qol_2'])], burst=burst))
    return rows
