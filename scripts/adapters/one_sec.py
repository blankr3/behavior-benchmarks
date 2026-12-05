"""one sec (Grüning, Riedel & Lorenz-Spreen 2023): a friction app that delays the opening of apps a person chose to cut down on
(a breathing pause, then 'continue to the app?' or close). 280 users logged for 6 weeks: every attempt to open a target app and
whether they went on to open it or dismissed it."""
import collections, csv, hashlib, json, os, urllib.request
from schema import ev

DS, DOMAIN = 'one_sec', 'digital wellbeing'
FILES = {'akq8s': 'main_dataset_beh.csv', '6hvfs': 'count_participants_attempts.csv', '56qnv': 'dataset_survey.csv'}

META = {'name': DS, 'title': 'one sec: six weeks of logged attempts to open target apps behind a friction self-nudge, opened or dismissed',
        'domain': DOMAIN, 'url': 'https://osf.io/p4wy6/',
        'citation': ('Grüning DJ, Riedel F, Lorenz-Spreen P. Directing smartphone use through the self-nudge app one sec. '
                     'Proceedings of the National Academy of Sciences 120(8), e2213114120 (2023). Data: OSF https://osf.io/p4wy6/.'),
        'license': 'none stated', 'redistribute': False, 'access': 'open download (OSF)', 'people': 280,
        'design': 'observational app log (6 weeks after installing a friction intervention)',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': False, 'measure': False, 'turn': False},
        'notes': ('Users of the iOS app one sec who chose target apps (mostly social media) to cut down on; one sec puts a short '
                  'breathing pause in front of every opening, then asks whether to continue to the app. Units: 280 people with log data '
                  '(main_dataset_beh.csv, participantUuid). t = days since one sec was set up (secondsSinceOneSecSetup / 86400; the first '
                  'logged attempt is a few minutes after setup, so t does not start at exactly 0); logging covers days 0-42. '
                  'Each logged attempt to open a target app is an opportunity row (available True: the friction appeared every time) '
                  'followed by one behavior row: digital.app_open (value 1, the person went on to open the app) or '
                  'digital.app_open_dismissed (value 1, they closed it instead: acting on the intention to use the app less). Daily sums of '
                  'the two names give opened and dismissed attempts per day. The intervention is the same at every attempt (not randomized), '
                  'so there are no prompt rows. There are no intention rows: the person\'s goal (less use) is the premise of installing the '
                  'app, not a logged per-day plan. Which target app an attempt was for, and the time of day as a clock time, are not in the '
                  'data. Two seconds values are written in scientific notation by R (1E+05) and are read as numbers. '
                  'Not converted: dataset_survey.csv (857 in-app survey answers on problems, goals and self-rated consumption before/after; '
                  'it has no participant id, so it cannot be linked to the log) and dataset_exp.csv (a separate controlled experiment, '
                  '500 people, no behavior log). Sanity: 35.5% of 215,134 attempts were dismissed (paper: 36%); attempts per week fell '
                  'from 46,458 in week 1 to 29,316 in week 6 (-37%, as in the paper).')}
TAXONOMY = {'behaviors': {'digital.app_open': 'opened an app the person had marked to use less (one per opening, app log)',
                          'digital.app_open_dismissed': 'an attempt to open an app marked to use less, dismissed at a friction prompt instead (one per attempt, app log)'},
            'constructs': {}, 'crosswalk': {}}

def osf(guid, dst):
    """Download an OSF file by guid via the API's storage link, checked against OSF's sha256."""
    if os.path.exists(dst): return
    a = json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.osf.io/v2/files/{guid}/', headers={'User-Agent': 'behavior-benchmarks'})))['data']
    req = urllib.request.Request(a['links']['upload'] if 'upload' in a['links'] else a['links']['download'], headers={'User-Agent': 'behavior-benchmarks'})
    with urllib.request.urlopen(req) as r, open(dst + '.part', 'wb') as o:
        while True:
            b = r.read(1 << 20)
            if not b: break
            o.write(b)
    want = a['attributes'].get('extra', {}).get('hashes', {}).get('sha256')
    if want and hashlib.sha256(open(dst + '.part', 'rb').read()).hexdigest() != want: raise SystemExit(f'{DS}: {guid} checksum differs')
    os.replace(dst + '.part', dst)

def fetch(raw):
    for g, f in FILES.items(): osf(g, os.path.join(raw, f))

def build(raw):
    with open(os.path.join(raw, 'main_dataset_beh.csv'), newline='', encoding='utf-8') as f:
        data = [(r['participantUuid'], float(r['secondsSinceOneSecSetup']), r['action'], int(r['week'])) for r in csv.DictReader(f, delimiter=';')]
    data.sort(key=lambda x: (x[0], x[1]))
    rows, seq = [], collections.Counter()
    for u, s, act, wk in data:
        t = round(s / 86400, 5); n = seq[u]; seq[u] += 1
        rows.append(ev(DS, DOMAIN, u, t, n, 'opportunity', available=True, planned=False, week=wk))
        rows.append(ev(DS, DOMAIN, u, t, n, 'behavior', behavior='digital.app_open' if act == 'openedApp' else 'digital.app_open_dismissed',
                       value=1, unit_of_measure='attempt', source='log', window='attempt'))
    return rows
