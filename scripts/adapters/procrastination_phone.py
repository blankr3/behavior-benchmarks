"""Caught in the moment (Aalbers, vanden Abeele, Hendrickson, de Marez, Keijsers): 221 students reported momentary procrastination
5 times a day for 30 days while an app logged their smartphone use; plus the 30-person pilot that validated the procrastination items."""
import collections, csv, hashlib, io, json, os, urllib.request, zipfile
from datetime import datetime, timedelta
from schema import ev

DS, DOMAIN = 'procrastination_phone', 'procrastination'
FILES = {'5q84g': 'OSF_data.zip', 'yb48d': 'survey_responses_4761.csv'}
# Mplus input files in the zip: columns person, s (usage pattern per hour since the previous survey), p (procrastination, 999 = none), time (hours)
PATTERNS = {'to': ('digital.phone_use', 'minutes per hour'), 'sm': ('digital.social_media', 'minutes per hour'),
            'me': ('digital.messaging', 'minutes per hour'), 'br': ('digital.browsing', 'minutes per hour'),
            'ga': ('digital.games', 'minutes per hour'), 'vs': ('digital.video_streaming', 'minutes per hour'),
            'no': ('digital.notifications', 'notifications per hour'), 'fr': ('digital.phone_use_fragmentation', 'fragmentation index (higher = more fragmented)')}

META = {'name': DS, 'title': 'Caught in the moment: momentary procrastination (ESM, 5 a day for 30 days) and passively logged smartphone use',
        'domain': DOMAIN, 'url': 'https://osf.io/r4jtc/',
        'citation': ('Aalbers G, vanden Abeele MMP, Hendrickson AT, de Marez L, Keijsers L. Caught in the moment: Are there person-specific '
                     'associations between momentary procrastination and passively measured smartphone use? Mobile Media & Communication '
                     '10(1), 115-135 (2022). Data: OSF https://osf.io/r4jtc/ ; pilot: Aalbers G, Keijsers L, Hendrickson AT, vanden Abeele '
                     'MMP, Experience Sampling Measures of Stress (StrESS-2), Fatigue (tirednESS-3), and Procrastination (GPS-ESM-3): A '
                     'Validation Study, OSF https://osf.io/qvj8g/.'),
        'license': 'none stated', 'redistribute': False, 'access': 'open download (OSF)', 'people': 251,
        'design': 'observational ESM (5 pseudo-random prompts a day, 30 days) with passive smartphone logging; plus a 30-person ESM pilot',
        'has': {'intention': False, 'behavior': True, 'report': True, 'prompt': False, 'measure': True, 'turn': False},
        'notes': ('Main study (units main:<person>, 221 Tilburg University students, 2019): Ethica prompted 5 times a day at pseudo-random '
                  'times between 8:30 and 22:30 for 30 days (50 minutes to answer, a reminder at 45; one missed survey a day could be '
                  'made up by self-starting one). The shared data are the authors\' Mplus input files (one per usage pattern, rows '
                  'aligned): person, usage per hour since the previous survey, procrastination, time in hours. Rows are survey slots '
                  '(149 per person on average, about the 150 scheduled); procrastination 999 on 5,709 of 32,860 rows is read as a missed '
                  'survey (answered False; 27,151 answered = the paper\'s 27,151 observations). This reading is ours: the files do not say '
                  'so. t = time / 24 = days since the person\'s first survey slot; no calendar dates or clock times. Per slot: a report '
                  'row, a measure (construct procrastination, GPS-ESM-3: mean of 3 items on 1-7 "since the last survey": I delayed before '
                  'starting on work I have to do / I wasted time by doing other things than what I had intended to do / I thought: I\'ll '
                  'do it later), and 8 behavior rows from the mobileDNA log for the interval since the previous survey, as rates per hour: '
                  'digital.phone_use (total minutes), digital.social_media, digital.messaging, digital.browsing, digital.games, '
                  'digital.video_streaming (minutes), digital.notifications (count) and digital.phone_use_fragmentation (the authors\' '
                  'inverted fragmentation metric). The first slot of each person has usage from before the first survey (as in the file). '
                  'Pilot (units pilot:<user>, 30 people, Nov-Dec 2019, about 30 surveys each): only completed surveys are in the file, so '
                  'every report row is answered; latency = hours from the scheduled to the response time; the measure is the mean of the '
                  'three pilot procrastination items (wasted time; said I\'ll do it tomorrow; delayed before starting), 1-7. Pilot stress, '
                  'fatigue and mood items, and the cross-sectional survey (survey_responses_4797.csv), are not converted. Sanity: mean of person means of '
                  'total phone use 12.44 minutes per hour (paper: 12.44); 27,151 answered of 32,860 slots (83%).')}
TAXONOMY = {'behaviors': {'digital.phone_use': 'time on the smartphone (all apps), minutes per hour in the window (app log)',
                          'digital.social_media': 'time in social media apps, minutes per hour in the window (app log)',
                          'digital.messaging': 'time in messenger apps, minutes per hour in the window (app log)',
                          'digital.browsing': 'time in web browsers, minutes per hour in the window (app log)',
                          'digital.games': 'time in game apps, minutes per hour in the window (app log)',
                          'digital.video_streaming': 'time in video streaming apps, minutes per hour in the window (app log)',
                          'digital.notifications': 'notifications received, per hour in the window (app log)',
                          'digital.phone_use_fragmentation': 'how fragmented smartphone use is in the window: quick switching between apps and sessions (app log)'},
            'constructs': {'procrastination': 'self-rated delaying of intended work (e.g. GPS-ESM: delayed starting, wasted time on other things)'},
            'crosswalk': {}}

def osf(guid, dst):
    if os.path.exists(dst): return
    a = json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.osf.io/v2/files/{guid}/', headers={'User-Agent': 'behavior-benchmarks'})))['data']
    with urllib.request.urlopen(urllib.request.Request(a['links']['upload'], headers={'User-Agent': 'behavior-benchmarks'})) as r, open(dst + '.part', 'wb') as o:
        o.write(r.read())
    want = a['attributes'].get('extra', {}).get('hashes', {}).get('sha256')
    if want and hashlib.sha256(open(dst + '.part', 'rb').read()).hexdigest() != want: raise SystemExit(f'{DS}: {guid} checksum differs')
    os.replace(dst + '.part', dst)

def fetch(raw):
    for g, f in FILES.items(): osf(g, os.path.join(raw, f))

def item(s):
    s = (s or '').strip()
    return int(s.split(')')[0].replace('(ID', '')) if s.startswith('(ID') else None

def build(raw):
    rows = []
    with zipfile.ZipFile(os.path.join(raw, 'OSF_data.zip')) as z:
        cols = {k: z.read(f'OSF data/{k}.csv').decode().split('\n') for k in PATTERNS}
    lines = {k: [l.split() for l in v if l.strip()] for k, v in cols.items()}
    n = len(lines['to']); assert all(len(v) == n for v in lines.values())
    asked = collections.Counter(); t0 = {}
    for i in range(n):
        base = lines['to'][i]; u = 'main:' + base[0]; hrs = float(base[3]); t0.setdefault(u, hrs)
        t = round((hrs - t0[u]) / 24, 4); p = float(base[2]); ans = p != 999
        rows.append(ev(DS, DOMAIN, u, t, i, 'report', asked_by='app', answered=ans, latency=None, value=None,
                       within='50 minutes (ESM survey, reminder at 45)', asked_index=asked[u]))
        asked[u] += 1
        if ans: rows.append(ev(DS, DOMAIN, u, t, i, 'measure', construct='procrastination', instrument='GPS-ESM-3, mean of 3 items, 1-7, since the last survey', value=round(p, 3), range=[1, 7]))
        for k, (b, unit) in PATTERNS.items():
            x = lines[k][i]; assert x[0] == base[0] and x[3] == base[3]
            if x[1] != '999':
                rows.append(ev(DS, DOMAIN, u, t, i, 'behavior', behavior=b, value=round(float(x[1]), 4), unit_of_measure=unit, source='log', window='since the previous survey'))
    with open(os.path.join(raw, 'survey_responses_4761.csv'), newline='', encoding='utf-8') as f: pilot = list(csv.DictReader(f))
    TZ = {'CET': 1, 'EET': 2}
    def when(s):                                       # to CET clock time (32 surveys were answered on Eastern European time)
        if not s or s == 'NA': return None
        d, h, z = s.split(); return datetime.fromisoformat(f'{d} {h}') - timedelta(hours=TZ[z] - 1)
    its = ['X.23_SAQ..I.wasted.time.by.doing.other.things.than.what.I.had.intended.to.do', 'X.26_SAQ..I.said.I.ll.do.it.tomorrow.',
           'X.27_SAQ..I.delayed.before.starting.on.work.I.have.to.do.']
    pilot.sort(key=lambda r: (r['Name'], when(r['Scheduled.Time'])))
    p0 = {}
    for i, r in enumerate(pilot):
        u = 'pilot:' + r['Name'].replace('User #', ''); s = when(r['Scheduled.Time']); resp = when(r['Response.Time'])
        p0.setdefault(u, s.replace(hour=0, minute=0, second=0)); t = round((s - p0[u]).total_seconds() / 86400, 4)
        rows.append(ev(DS, DOMAIN, u, t, i, 'report', asked_by='app', answered=resp is not None,
                       latency=round((resp - s).total_seconds() / 3600, 3) if resp else None, value=None, within='ESM survey (pilot)', asked_index=asked[u]))
        asked[u] += 1
        v = [item(r[c]) for c in its]; v = [x for x in v if x is not None]
        if v: rows.append(ev(DS, DOMAIN, u, t, i, 'measure', construct='procrastination', instrument='pilot: mean of 3 procrastination items, 1-7 (wasted time; I\'ll do it tomorrow; delayed starting)',
                             value=round(sum(v) / len(v), 3), range=[1, 7], items=len(v)))
    return rows
