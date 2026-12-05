"""Drink Less notification trial (Bell et al. 2023): 349 users micro-randomized daily at 8 pm for 30 days (no message 40%,
standard message 30%, new message 30%), plus two parallel arms (standard message at 11 am daily; no notifications)."""
import collections, csv, hashlib, json, os, subprocess, urllib.request
from datetime import datetime, timezone
from schema import ev

DS, DOMAIN = 'drink_less_mrt', 'alcohol reduction'
API = 'https://api.osf.io/v2/nodes/w3szp/files/osfstorage/61f7a9e7102f92055db18cc2/'  # the "Data" folder of osf.io/w3szp
NEED = {'FINAL Dataset_A.rds': 'Dataset_A', 'FINAL Dataset_C.rds': 'Dataset_C', 'FINAL Dataset_D.rds': 'Dataset_D',
        'FINAL Data Dictionary for 4 shared datasets .docx': 'dictionary.docx'}
DAYS = range(1, 31)

META = {'name': DS, 'title': 'Drink Less: micro-randomized trial of daily 8 pm notifications in an alcohol reduction app',
        'domain': DOMAIN, 'url': 'https://osf.io/w3szp/',
        'citation': ('Bell L, Garnett C, Bao Y, Cheng Z, Qian T, Perski O, Potts HWW, Williamson E. How Notifications Affect Engagement With '
                     'a Behavior Change App: Results From a Micro-Randomized Trial. JMIR mHealth and uHealth 11, e38342 (2023).'),
        'license': 'none stated', 'redistribute': False, 'access': 'open download (OSF)', 'people': 566,
        'design': 'micro-randomized trial (daily, 3 options) with two parallel arms (fixed standard notification; none)',
        'has': {'intention': False, 'behavior': True, 'report': True, 'prompt': True, 'measure': True, 'turn': False},
        'notes': ('UK adults with AUDIT >= 8 who downloaded Drink Less in Jan-Mar 2020. Units: 566 people (Dataset D): 349 MRT, 120 standard '
                  'arm (the standard message "Please complete your mood and drinks diary" at 11 am daily), 97 no-notification arm; the arm '
                  'is on every row (arm_policy). t = days since onboarding (day 0); decision points are day 1..30 at 8 pm (t = d + 20/24). '
                  'MRT rows come from Dataset A, the analysis file of the paper: opportunity (all available) + prompt + report + two '
                  'behaviors per decision point. prompt: prompted = a notification was sent (Treatment), arm = standard / new / none '
                  '(Subversion Y / X / Z; the dictionary maps Y to standard, X to new), content = the message text, p_prompt = P(any '
                  'notification) = 0.6 (so prompted - p_prompt is the centered treatment for "any prompt"), p_assigned = probability of the '
                  'option actually given (Prob B: 0.3 / 0.3 / 0.4), p_arms = all three. behavior app_engagement.open: window "app opened '
                  '8-9pm" = Primary Outcome, before = Already Engaged (opened 8-9pm the day before; the same window a day earlier); and '
                  'window "app opened 8pm to 8pm next day" = Outcome 24 hour (before None). Opportunity rows carry the paper\'s time-varying '
                  'covariates: used_before_8pm, used_after_9pm_day_before, habituation (a notification the day before). report: one per '
                  'notification sent, answered = opened the app 8-9pm (the dictionary has no diary-completion data, so this is engagement, '
                  'not a completed diary), latency = hours from 8 pm to the first session start. Daily behavior rows (window "day", all 566 '
                  'people, days 1..30) count session starts per day from Dataset C (Europe/London clock); Dataset C\'s own day index '
                  'reproduces the Primary Outcome exactly (10,470 of 10,470). Dataset B is not used: its localScheduledDate is often a day off '
                  'from Dataset A for the same day index. measure: baseline AUDIT total (alcohol_use_risk). Gender and employment were imputed '
                  'for 60 people by the authors; age, gender, employment are on the measure row. The .rds files are converted to csv in '
                  'fetch() with the rdata package (uv run), strings forced to UTF-8 (the files mark UTF-8 text as native).')}
TAXONOMY = {'behaviors': {'app_engagement.open': 'opened the intervention app at least once in the window (0/1, app log)',
                          'app_engagement.sessions': 'app sessions started in the window (app log)'},
            'constructs': {'alcohol_use_risk': 'AUDIT total score, 0-40 (8+ hazardous, 16+ harmful, 20+ possible dependence)'},
            'crosswalk': {}}

# Runs under `uv run --with rdata --with pandas python -I -c CONVERT <in.rds> <out.csv>`: reads the .rds as data and writes a csv.
CONVERT = r'''
import sys, numpy as np, pandas as pd, rdata
from rdata.conversion import _conversion as cv
def posixlt(v):
    sec, mi, hr, md, mo, yr = v[:6]
    return pd.to_datetime(pd.DataFrame({'year': yr + 1900, 'month': mo + 1, 'day': md, 'hour': hr, 'minute': mi, 'second': np.floor(sec)}), errors='coerce')
def frame(obj, attrs):
    return cv.dataframe_constructor({k: posixlt(v) if isinstance(v, list) and len(v) in (9, 10, 11) else v for k, v in obj.items()}, attrs)
C = {**rdata.conversion.DEFAULT_CLASS_MAP, 'vctrs_list_of': lambda o, a: np.array([None] * len(o), dtype=object), 'data.frame': frame}
df = rdata.read_rds(sys.argv[1], constructor_dict=C, default_encoding='utf-8', force_default_encoding=True)
df.to_csv(sys.argv[2], index=False)
'''

def fetch(raw):
    listing = None
    for name, out in NEED.items():
        dst = os.path.join(raw, out + ('.rds' if out.startswith('Dataset') else ''))
        if not os.path.exists(dst):
            if listing is None:
                listing = {x['attributes']['name']: x for x in json.load(urllib.request.urlopen(API))['data']}
            f = listing[name]
            urllib.request.urlretrieve(f['links']['upload'], dst + '.part')  # the storage URL; osf.io/download/ can serve a bot check page
            want = f['attributes'].get('extra', {}).get('hashes', {}).get('sha256')
            if want and hashlib.sha256(open(dst + '.part', 'rb').read()).hexdigest() != want: raise SystemExit(f'{DS}: {name} checksum differs')
            os.replace(dst + '.part', dst)
        if out.startswith('Dataset') and not os.path.exists(os.path.join(raw, out + '.csv')):
            here = os.path.dirname(os.path.abspath(__file__))
            subprocess.run(['uv', 'run', '-q', '--python', '3.12', '--with', 'rdata', '--with', 'pandas', 'python', '-I', '-W', 'ignore', '-c', CONVERT,
                            dst, os.path.join(raw, out + '.csv.part')], check=True, cwd=here)
            os.replace(os.path.join(raw, out + '.csv.part'), os.path.join(raw, out + '.csv'))

def read(raw, name):
    with open(os.path.join(raw, name + '.csv'), newline='', encoding='utf-8') as f: return list(csv.DictReader(f))

def i(x): return int(float(x))

def build(raw):
    from zoneinfo import ZoneInfo
    london = ZoneInfo('Europe/London')
    A, C, D = read(raw, 'Dataset_A'), read(raw, 'Dataset_C'), read(raw, 'Dataset_D')
    policy = {'1': 'standard notification 11am daily', '2': 'micro-randomized 8pm', '3': 'no notifications'}
    arm_of = {d['ID']: policy[d['trialVersion']] for d in D}
    # session starts: per person and day (Dataset C's own day index), with the London clock time
    sessions, first20 = collections.Counter(), {}
    for c in C:
        loc = datetime.fromtimestamp(float(c['screen_view']), timezone.utc).astimezone(london)
        k = (c['ID'], i(c['days_since_download'])); sessions[k] += 1
        if loc.hour == 20: first20[k] = min(first20.get(k, 99), (loc.minute * 60 + loc.second) / 3600)
    rows, asked = [], collections.Counter()
    for d in D:
        u = d['ID']
        rows.append(ev(DS, DOMAIN, u, 0, 0, 'measure', construct='alcohol_use_risk', instrument='AUDIT (baseline)', value=i(d['AUDIT_score']),
                       range=[0, 40], when='intake', age=i(d['age']), female=i(d['gender']), employment={'0': 'non-manual', '1': 'manual', '2': 'other'}[str(i(d['employment_type']))],
                       arm_policy=arm_of[u]))
        for day in DAYS:
            rows.append(ev(DS, DOMAIN, u, day, 100 + day, 'behavior', behavior='app_engagement.sessions', value=sessions[(u, day)], unit_of_measure='sessions',
                           source='log', window='day', arm_policy=arm_of[u]))
    arms = {'Y': 'standard', 'X': 'new', 'Z': 'none'}
    for a in sorted(A, key=lambda a: (a['ID'], i(a['days_since_download']))):
        u, day = a['ID'], i(a['days_since_download']); t = round(day + 20 / 24, 4); arm = arms[a['subversion']]
        sent = a['treatment'] == '1'
        rows.append(ev(DS, DOMAIN, u, t, day, 'opportunity', available=True, planned=False, used_before_8pm=i(a['before_8pm']),
                       used_after_9pm_day_before=i(a['after_9pm_day_before']), habituation=i(a['habituation']), already_engaged=i(a['already_engaged']),
                       arm_policy=arm_of[u]))
        rows.append(ev(DS, DOMAIN, u, t, day, 'prompt', prompted=sent, p_prompt=0.6, arm=arm, content=a['message'] or None,
                       p_assigned=float(a['prob_B']), p_arms={'none': 0.4, 'standard': 0.3, 'new': 0.3}, arm_policy=arm_of[u]))
        opened = a['primary_outcome'] == '1'
        if sent:
            lat = first20.get((u, day)) if opened else None
            rows.append(ev(DS, DOMAIN, u, t, day, 'report', asked_by='app', answered=opened, latency=round(lat, 3) if lat is not None else None,
                           value=None, within='1 hour (app opened 8-9pm)', asked_index=asked[u], arm_policy=arm_of[u]))
            asked[u] += 1
        rows.append(ev(DS, DOMAIN, u, t, day, 'behavior', behavior='app_engagement.open', value=int(opened), before=i(a['already_engaged']),
                       unit_of_measure='opened (0/1)', source='log', window='app opened 8-9pm', arm_policy=arm_of[u]))
        rows.append(ev(DS, DOMAIN, u, t, day, 'behavior', behavior='app_engagement.open', value=i(a['outcome_24hour']), before=None,
                       unit_of_measure='opened (0/1)', source='log', window='app opened 8pm to 8pm next day', arm_policy=arm_of[u]))
    return rows
