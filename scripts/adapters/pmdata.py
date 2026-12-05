"""PMData (Simula): 16 people logged daily wellness (PMSys app), training sessions (session RPE) and wore a Fitbit Versa 2
for 5 months (Nov 2019 - Mar 2020)."""
import collections, csv, io, json, os, urllib.request, zipfile
from datetime import date, datetime, timedelta
from schema import ev

DS, DOMAIN = 'pmdata', 'physical activity'
URL = 'https://datasets.simula.no/downloads/pmdata.zip'
SIZE = 1416129266
START, END = date(2019, 11, 1), date(2020, 3, 31)

META = {'name': DS, 'title': 'PMData: a sports logging dataset (daily wellness reports, training sessions, Fitbit steps and sleep)',
        'domain': DOMAIN, 'url': 'https://datasets.simula.no/pmdata/',
        'citation': ('Thambawita V, Hicks SA, Borgli H, Stensland HK, Jha D, Svensen MK, Pettersen SA, Johansen D, Johansen HD, Pettersen SD, '
                     'Nordvang S, Pedersen S, Gjerdrum A, Grønli TM, Fredriksen PM, Eg R, Hansen K, Fagernes S, Claudi C, Biørn-Hansen A, '
                     'Nguyen DTD, Kupka T, Hammer HL, Jain R, Riegler MA, Halvorsen P. PMData: a sports logging dataset. Proceedings of the 11th '
                     'ACM Multimedia Systems Conference (MMSys 2020), 231-236. doi:10.1145/3339825.3394926'),
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download', 'people': 16,
        'design': 'observational self-tracking cohort (5 months)',
        'has': {'intention': False, 'behavior': True, 'report': True, 'prompt': False, 'measure': True, 'turn': False},
        'notes': (
            '16 adults in Norway (demographics in participant-overview.xlsx, not converted) used the PMSys app and a Fitbit Versa 2 from '
            '2019-11-01 to 2020-03-31. unit = participant (p01..p16); t = days since the participant\'s first wellness report (their onboarding; '
            'joining dates run to mid-November), fractional with the Norwegian clock time (UTC+1) for app reports. '
            'Reports: one ask per calendar day from the first wellness report to 2020-03-31 (the study end), answered = a wellness form that day '
            '(a few days have two forms: the first counts, the second is left out). There is no record of reminders, so the daily ask is the '
            'study\'s request to report every day, not a logged prompt; latency is unknown. exposure_day = days since the first report. '
            'Measures from each wellness form (PMSys 1-5 scales where the dataset page says 3 = normal, 1-2 below normal, 4-5 above normal; in PMSys '
            'the higher score is the better state, e.g. stress 5 = very relaxed, fatigue 5 = very fresh, soreness 5 = feeling great, so they get '
            'their own constructs instead of perceived_stress / fatigue, whose direction is the opposite): mood, sleep_quality, wellness_fatigue, '
            'wellness_stress, wellness_soreness, training_readiness (0-10). Self-reported sleep_duration_h -> behavior sleep.hours (self). '
            'Training sessions (srpe.csv: end time, activity, perceived exertion 0-10, minutes) are summed per day: '
            'physical_activity.training_minutes_self and physical_activity.training_load_srpe (RPE x minutes, arbitrary units), source self, '
            'activities and sessions on the row; days without a session have no row (a missing log and a rest day look the same). '
            'Fitbit: minute steps summed per local day (physical_activity.steps; days with 0 steps are left out as not worn), very + moderately '
            'active minutes (physical_activity.mvpa_minutes), and minutes asleep per night from the sleep logs summed by dateOfSleep '
            '(sleep.minutes_asleep; naps included, main_sleep_minutes on the row). Not converted: heart rate, calories, distance, sleep score, '
            'injuries, the Google Forms log (meals, weight, glasses of fluid, alcohol yes/no; 15 people) and the food photos.')}
TAXONOMY = {'behaviors': {'physical_activity.training_minutes_self': 'minutes of training sessions logged by the person (session RPE log), summed per day',
                          'physical_activity.training_load_srpe': 'session RPE training load: perceived exertion (0-10) x minutes, summed per day (arbitrary units, self-reported)'},
            'constructs': {'wellness_fatigue': 'PMSys wellness fatigue, 1-5, higher = fresher (3 normal)',
                           'wellness_stress': 'PMSys wellness stress, 1-5, higher = more relaxed (3 normal)',
                           'wellness_soreness': 'PMSys wellness muscle soreness, 1-5, higher = less sore (3 normal)',
                           'training_readiness': 'self-rated readiness to train today, 0-10 (PMSys)'},
            'crosswalk': {}}

def fetch(raw):
    p = os.path.join(raw, 'pmdata.zip')
    if os.path.exists(p) and os.path.getsize(p) == SIZE: return
    if not os.path.exists(p + '.part') or os.path.getsize(p + '.part') != SIZE:
        req = urllib.request.Request(URL, headers={'User-Agent': 'behavior-benchmarks'})
        with urllib.request.urlopen(req, timeout=600) as r, open(p + '.part', 'wb') as o:
            while True:
                b = r.read(1 << 22)
                if not b: break
                o.write(b)
    if os.path.getsize(p + '.part') != SIZE: raise SystemExit(f'{DS}: download incomplete ({os.path.getsize(p + ".part")} of {SIZE} bytes)')
    zipfile.ZipFile(p + '.part').testzip()
    os.replace(p + '.part', p)

def local(s):
    """'2019-11-01T08:31:40.751Z' (UTC) -> Norwegian clock time (UTC+1, winter time over the whole study)."""
    return datetime.strptime(s[:19], '%Y-%m-%dT%H:%M:%S') + timedelta(hours=1)

def num(x):
    try: return float(x)
    except (TypeError, ValueError): return None

WELL = (('mood', 'mood', 'PMSys wellness mood, 1-5 (3 normal, higher better)', [1, 5]),
        ('sleep_quality', 'sleep_quality', 'PMSys wellness sleep quality, 1-5 (3 normal, higher better)', [1, 5]),
        ('fatigue', 'wellness_fatigue', 'PMSys wellness fatigue, 1-5 (higher = fresher)', [1, 5]),
        ('stress', 'wellness_stress', 'PMSys wellness stress, 1-5 (higher = more relaxed)', [1, 5]),
        ('soreness', 'wellness_soreness', 'PMSys wellness soreness, 1-5 (higher = less sore)', [1, 5]),
        ('readiness', 'training_readiness', 'PMSys readiness to train, 0-10', [0, 10]))

def build(raw):
    z = zipfile.ZipFile(os.path.join(raw, 'pmdata.zip'))
    names = set(z.namelist())
    table = lambda f: list(csv.DictReader(io.TextIOWrapper(z.open(f), encoding='utf-8', newline='')))
    js = lambda f: json.loads(z.read(f)) if f in names else []
    rows = []
    for p in sorted({n.split('/')[0] for n in names if n.startswith('p') and '/' in n}):
        W = table(f'{p}/pmsys/wellness.csv') if f'{p}/pmsys/wellness.csv' in names else []
        forms = {}
        for w in sorted(W, key=lambda w: w['effective_time_frame']):
            at = local(w['effective_time_frame']); forms.setdefault(at.date(), (at, w))
        if not forms: continue
        d0 = min(forms)
        day = lambda d: (d - d0).days
        E = lambda t, seq, kind, **k: rows.append(ev(DS, DOMAIN, p, t, seq, kind, **k))
        n = 0
        d = d0
        while d <= END:
            if d >= START:
                f = forms.get(d)
                if f:
                    at, w = f; t = round(day(d) + (at.hour * 3600 + at.minute * 60 + at.second) / 86400, 4)
                    E(t, 0, 'report', asked_by='app', answered=True, latency=None, within='the day', asked_index=n, exposure_day=day(d),
                      value={k: num(w[k]) for k, *_ in WELL})
                    for k, con, ins, rg in WELL:
                        v = num(w[k])
                        if v is not None: E(t, 1, 'measure', construct=con, instrument=ins, value=v, range=rg, when='daily wellness form')
                    sh = num(w['sleep_duration_h'])
                    if sh is not None: E(t, 2, 'behavior', behavior='sleep.hours', value=sh, unit_of_measure='hours', source='self', window='last night')
                else:
                    E(day(d), 0, 'report', asked_by='app', answered=False, latency=None, within='the day', asked_index=n, exposure_day=day(d))
                n += 1
            d += timedelta(days=1)
        # training sessions, per day
        tr = collections.defaultdict(lambda: {'min': 0.0, 'load': 0.0, 'n': 0, 'acts': set()})
        if f'{p}/pmsys/srpe.csv' in names:
            for s in table(f'{p}/pmsys/srpe.csv'):
                m, r = num(s['duration_min']), num(s['perceived_exertion'])
                if m is None: continue
                x = tr[local(s['end_date_time']).date()]; x['min'] += m; x['n'] += 1
                if r is not None: x['load'] += r * m
                x['acts'].update(a.strip(" '\"") for a in s['activity_names'].strip('[]').split(',') if a.strip(" '\""))
        for dd, x in sorted(tr.items()):
            if dd < d0: continue
            E(day(dd), 3, 'behavior', behavior='physical_activity.training_minutes_self', value=x['min'], unit_of_measure='minutes', source='self', window='day',
              sessions=x['n'], activities=sorted(x['acts']))
            E(day(dd), 3, 'behavior', behavior='physical_activity.training_load_srpe', value=x['load'], unit_of_measure='RPE x minutes (AU)', source='self', window='day', sessions=x['n'])
        # Fitbit: minute steps -> day; active minutes per day; sleep per night
        steps = collections.Counter()
        for s in js(f'{p}/fitbit/steps.json'): steps[s['dateTime'][:10]] += int(float(s['value']))
        act = collections.Counter()
        for f in ('very_active_minutes', 'moderately_active_minutes'):
            for s in js(f'{p}/fitbit/{f}.json'): act[s['dateTime'][:10]] += int(float(s['value']))
        sleep, main = collections.Counter(), collections.Counter()
        for s in js(f'{p}/fitbit/sleep.json'):
            sleep[s['dateOfSleep']] += s.get('minutesAsleep') or 0
            if s.get('mainSleep'): main[s['dateOfSleep']] += s.get('minutesAsleep') or 0
        for ds_, v in sorted(steps.items()):
            dd = date.fromisoformat(ds_)
            if v > 0 and dd >= d0: E(day(dd), 4, 'behavior', behavior='physical_activity.steps', value=v, unit_of_measure='steps', source='sensor', window='day')
        for ds_, v in sorted(act.items()):
            dd = date.fromisoformat(ds_)
            if dd >= d0 and steps.get(ds_, 0) > 0:
                E(day(dd), 4, 'behavior', behavior='physical_activity.mvpa_minutes', value=v, unit_of_measure='minutes (Fitbit very + fairly active)', source='sensor', window='day')
        for ds_, v in sorted(sleep.items()):
            dd = date.fromisoformat(ds_)
            if dd >= d0 and v > 0:
                E(day(dd), 4, 'behavior', behavior='sleep.minutes_asleep', value=v, unit_of_measure='minutes', source='sensor', window='night ending that day', main_sleep_minutes=main.get(ds_))
    return rows
