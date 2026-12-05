"""NetHealth (University of Notre Dame): Fitbit activity and sleep of an undergraduate cohort, 2015-2019, plus dated survey scales."""
import csv, os, urllib.parse, urllib.request
from datetime import date, datetime
from schema import ev

META = {'name': 'nethealth', 'title': 'NetHealth: Fitbit activity and sleep of Notre Dame undergraduates, 2015-2019',
        'domain': 'physical activity', 'url': 'https://doi.org/10.5281/zenodo.21904040',
        'citation': 'Purta R, Mattingly S, Song L, et al. Experiences measuring sleep and physical activity patterns across a large college cohort '
                    'with fitbits. ISWC 2016. Data: NetHealth Project Data, Zenodo 10.5281/zenodo.21904040.',
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download', 'people': 722,
        'design': 'observational cohort (Fitbit + surveys each semester)',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': False, 'measure': True, 'turn': False},
        'notes': ('Students entering Notre Dame in 2015, followed up to 4 years. Daily Fitbit rows: steps (wear_percent = Fitbit compliance that day: '
                  'share of minutes with heart rate), MVPA minutes = fairly + very active minutes, minutes asleep = sum over all sleep episodes '
                  'with that sleep date (naps included), bedtime = time to bed of the longest episode, in hours from midnight (23:30 = -0.5, '
                  '01:30 = 1.5); window night = the Fitbit sleep date. The sleep date is Fitbit\'s (in the Fitbit API the date the sleep ends); the file does not say. 2,163 duplicate '
                  'person-days in the activity file: the row with the highest wear is kept. Activity days with wear under 50% '
                  '(about 12 hours; 34k of 357k days) are left out to keep the file under ~300 MB and because their steps are not comparable. Survey scales (wave 1-8, about one per semester) '
                  'are dated by that wave\'s survey start; t is None when the wave has a score but no start date. Only FitbitActivity, '
                  'FitbitSleep and BasicSurvey are used (CommEvents, 6 GB, is not). Calendar.csv (semester weeks, breaks) is fetched for reference.')}
TAXONOMY = {'behaviors': {'physical_activity.mvpa_minutes': 'minutes of moderate-to-vigorous activity in the day (sensor)',
                          'sleep.minutes_asleep': 'minutes asleep (sensor)'},
            'constructs': {'depressive_symptoms': 'depressive symptoms (CES-D)'}, 'crosswalk': {}}

Z = 'https://zenodo.org/api/records/21904040/files/{}/content'
ACT, SLEEP, SURVEY = 'FitbitActivity(1-30-20).csv', 'FitbitSleep(1-30-20).csv', 'BasicSurvey(3-6-20).csv'
MIN_WEAR = 50  # percent of the day with Fitbit heart rate
FILES = (ACT, SLEEP, SURVEY, 'Calendar.csv')
SCALES = {'SelfEff_exercise_scale': ('self_efficacy', 'exercise self-efficacy scale', [0, 100]),
          'SRQE_RAI': ('motivation_autonomy', 'SRQ-E (exercise) relative autonomy index', None),
          'Conscientiousness': ('conscientiousness', 'Big Five Inventory (BFI-44) conscientiousness', [1, 5]),
          'CESDOverall': ('depressive_symptoms', 'CES-D 20-item total', [0, 60])}

def fetch(raw):
    for f in FILES:
        p = os.path.join(raw, f)
        if not os.path.exists(p):
            urllib.request.urlretrieve(Z.format(urllib.parse.quote(f)), p + '.part'); os.replace(p + '.part', p)

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def hours_from_midnight(hms):
    h, m, s = (int(float(x)) for x in hms.split(':'))
    v = h + m / 60 + s / 3600
    return round(v - 24 if v >= 12 else v, 3)

def build(raw):
    rd = lambda f: csv.DictReader(open(os.path.join(raw, f), newline='', encoding='utf-8', errors='replace'))
    act = {}
    for r in rd(ACT):
        k = (r['egoid'], r['datadate'])
        if k not in act or (num(r['complypercent']) or 0) > (num(act[k]['complypercent']) or 0): act[k] = r
    sleep = {}
    for r in rd(SLEEP):
        sleep.setdefault((r['egoid'], r['dataDate']), []).append(r)
    surveys = []
    for r in rd(SURVEY):
        for w in range(1, 9):
            sd = r.get(f'StartDate_{w}') or ''
            when = datetime.strptime(sd, '%d%b%Y %H:%M:%S').date() if sd.strip() else None
            for col, (construct, instrument, rng) in SCALES.items():
                v = num(r.get(f'{col}_{w}'))
                if v is not None: surveys.append((r['egoid'], when, w, construct, instrument, rng, v))
    first = {}
    for (u, d) in list(act) + list(sleep):
        d = date.fromisoformat(d); first[u] = min(first.get(u, d), d)
    for u, when, *_ in surveys:
        if when: first[u] = min(first.get(u, when), when)
    T = lambda u, d: (d - first[u]).days
    rows = []
    for (u, d), r in act.items():
        if (num(r['complypercent']) or 0) < MIN_WEAR: continue
        t = T(u, date.fromisoformat(d))
        if num(r['steps']) is not None:
            rows.append(ev('nethealth', 'physical activity', u, t, 0, 'behavior', behavior='physical_activity.steps', value=int(num(r['steps'])),
                           unit_of_measure='steps', source='sensor', window='day', wear_percent=int(num(r['complypercent']))))
        fa, va = num(r['fairlyactiveminutes']), num(r['veryactiveminutes'])
        if fa is not None and va is not None:
            rows.append(ev('nethealth', 'physical activity', u, t, 1, 'behavior', behavior='physical_activity.mvpa_minutes', value=int(fa + va),
                           unit_of_measure='minutes', source='sensor', window='day'))
    for (u, d), eps in sleep.items():
        t = T(u, date.fromisoformat(d))
        rows.append(ev('nethealth', 'physical activity', u, t, 2, 'behavior', behavior='sleep.minutes_asleep', value=int(sum(num(e['minsasleep']) or 0 for e in eps)),
                       unit_of_measure='minutes', source='sensor', window='night'))
        main = max(eps, key=lambda e: num(e['bedtimedur']) or 0)
        if main['timetobed']:
            rows.append(ev('nethealth', 'physical activity', u, t, 3, 'behavior', behavior='sleep.bedtime', value=hours_from_midnight(main['timetobed']),
                           unit_of_measure='hours from midnight', source='sensor', window='night'))
    for u, when, w, construct, instrument, rng, v in surveys:
        if u not in first: continue  # survey-only people with no dated event: t cannot be placed
        rows.append(ev('nethealth', 'physical activity', u, T(u, when) if when else None, 4, 'measure', construct=construct, instrument=instrument,
                       value=v, range=rng, wave=w))
    return rows
