"""Fitbit data of Amazon Mechanical Turk respondents (Furberg et al. 2016): two monthly Fitabase exports, Mar 12 - May 12 2016."""
import collections, csv, io, os, urllib.request, zipfile
from datetime import datetime
from schema import ev

DS, DOMAIN = 'fitbit_mturk', 'physical activity'
BASE = 'https://zenodo.org/records/53894/files/'
ZIPS = ['mturkfitbit_export_3.12.16-4.11.16.zip', 'mturkfitbit_export_4.12.16-5.12.16.zip']  # later file wins on overlapping days

META = {'name': DS, 'title': 'FitBit Fitness Tracker Data (Amazon Mechanical Turk respondents, Mar-May 2016)', 'domain': DOMAIN,
        'url': 'https://zenodo.org/records/53894',
        'citation': 'Furberg R, Brinton J, Keating M, Ortiz A. Crowd-sourced Fitbit datasets 03.12.2016-05.12.2016. Zenodo (2016). doi:10.5281/zenodo.53894',
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download', 'people': 35,
        'design': 'observational (consumer wearable exports from an online survey)',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': False, 'measure': False, 'turn': False},
        'notes': ('Fitbit users recruited on Amazon Mechanical Turk who consented to share their Fitbit data via Fitabase; two exports '
                  '(3.12.16-4.11.16 and 4.12.16-5.12.16). Daily rows come from dailyActivity_merged.csv in both exports; where both have '
                  'the same person-day the later export wins (the first export also holds partial days at its edges). unit = Fitbit Id; '
                  't = days since the person\'s first day in the data. Behaviors per day: physical_activity.steps (TotalSteps); '
                  'physical_activity.mvpa_minutes = VeryActiveMinutes + FairlyActiveMinutes (Fitbit\'s own intensity cut points, '
                  'very/fairly/lightly/sedentary minutes are fields); physical_activity.calories_burned (Calories, Fitbit estimate '
                  'including BMR, so never 0); sleep.minutes_asleep summed over the sleep records that end on that calendar day, from '
                  'minuteSleep (value 1 = asleep; matches sleepDay TotalMinutesAsleep of the second export on 395 of 410 person-days), with time_in_bed. '
                  'A day with 0 steps and 1440 sedentary minutes is almost always a day the tracker was not worn: those days keep '
                  'their rows with not_worn true (steps value 0) so a reader can drop them. Sleep rows exist only for nights with '
                  'a sleep record (no row = not tracked, not "did not sleep"). Self-selected, small sample (35 Ids across the two exports); '
                  'heart rate, minute and hourly files and weight logs are left out.')}
TAXONOMY = {'behaviors': {'physical_activity.calories_burned': 'energy expended in the day, kcal including resting metabolism (wearable estimate)'},
            'constructs': {}, 'crosswalk': {}}

def fetch(raw):
    for z in ZIPS:
        p = os.path.join(raw, z)
        if not os.path.exists(p):
            urllib.request.urlretrieve(BASE + z, p + '.part'); os.replace(p + '.part', p)

def table(z, suffix):
    names = [n for n in z.namelist() if n.endswith(suffix)]
    return csv.DictReader(io.TextIOWrapper(z.open(names[0]), encoding='utf-8', newline='')) if names else []

def day(s): return datetime.strptime(s.split(' ')[0], '%m/%d/%Y').date()

def build(raw):
    act, sleep = {}, {}
    for zname in ZIPS:
        z = zipfile.ZipFile(os.path.join(raw, zname))
        for r in table(z, 'dailyActivity_merged.csv'): act[(r['Id'], day(r['ActivityDate']))] = r
        logs = collections.defaultdict(lambda: [None, 0, 0])   # logId -> [last minute, asleep, in bed]
        for r in table(z, 'minuteSleep_merged.csv'):
            L = logs[(r['Id'], r['logId'])]; t = datetime.strptime(r['date'], '%m/%d/%Y %I:%M:%S %p')
            if L[0] is None or t > L[0]: L[0] = t
            L[1] += r['value'] == '1'; L[2] += 1
        per = collections.defaultdict(lambda: [0, 0, 0])
        for (i, _), (end, asleep, bed) in logs.items():
            P = per[(i, end.date())]; P[0] += asleep; P[1] += bed; P[2] += 1
        for k, v in per.items(): sleep[k] = v   # later export wins
    first = {}
    for i, d in list(act) + list(sleep): first[i] = min(first.get(i, d), d)
    rows = []
    for (i, d), r in act.items():
        t = (d - first[i]).days; n = lambda k: int(float(r[k]))
        steps, sed = n('TotalSteps'), n('SedentaryMinutes')
        x = dict(source='sensor', window='day', date=d.isoformat(), not_worn=steps == 0 and sed >= 1440)
        rows.append(ev(DS, DOMAIN, i, t, 0, 'behavior', behavior='physical_activity.steps', value=steps, unit_of_measure='steps',
                       distance_km=round(float(r['TotalDistance']), 3), **x))
        rows.append(ev(DS, DOMAIN, i, t, 1, 'behavior', behavior='physical_activity.mvpa_minutes', value=n('VeryActiveMinutes') + n('FairlyActiveMinutes'),
                       unit_of_measure='minutes', very_active=n('VeryActiveMinutes'), fairly_active=n('FairlyActiveMinutes'),
                       lightly_active=n('LightlyActiveMinutes'), sedentary=sed, **x))
        rows.append(ev(DS, DOMAIN, i, t, 2, 'behavior', behavior='physical_activity.calories_burned', value=n('Calories'), unit_of_measure='kcal', **x))
    for (i, d), (asleep, bed, recs) in sleep.items():
        rows.append(ev(DS, DOMAIN, i, (d - first[i]).days, 3, 'behavior', behavior='sleep.minutes_asleep', value=asleep, unit_of_measure='minutes',
                       source='sensor', window='day', date=d.isoformat(), time_in_bed=bed, sleep_records=recs))
    return rows
