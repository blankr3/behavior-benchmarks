"""StayWell at Home (Aguilera, Figueroa et al.): 60-day CBT text-message program during COVID-19. Each day one supportive message
(category and 3-hour time window randomized, or chosen by a reinforcement-learning policy), then a mood question 3 hours later."""
import collections, csv, hashlib, json, os, re, subprocess, urllib.request
from datetime import date, datetime
from schema import ev

DS, DOMAIN = 'staywell_mrt', 'mental health'
GUID = 'sjdv5'
META = {'name': DS, 'title': 'StayWell at Home: daily CBT text messages, randomized or reinforcement-learned, with a daily mood question',
        'domain': DOMAIN, 'url': 'https://osf.io/ztbfh/',
        'citation': ('Arévalo Avalos MR, Xu J, Figueroa CA, Haro-Ramos AY, Chakraborty B, Aguilera A. The effect of cognitive behavioral '
                     'therapy text messages on mood: A micro-randomized trial. PLOS Digital Health 3(2), e0000449 (2024). Protocol: Figueroa CA '
                     'et al., JMIR Research Protocols 10(1), e23592 (2021). Data: OSF https://osf.io/ztbfh/.'),
        'license': 'none stated', 'redistribute': False, 'access': 'open download (OSF)', 'people': 956,
        'design': 'micro-randomized trial (daily message category and time window) in a uniform-random arm, next to a reinforcement-learning arm; two phases',
        'has': {'intention': False, 'behavior': False, 'report': True, 'prompt': True, 'measure': True, 'turn': False},
        'notes': ('US adults (English or Spanish) in two phases of a 60-day text-message program: Phase I (Apr-Dec 2020, 395 people in the '
                  'file) and Phase II (Dec 2020-Jun 2021, 561 ids, 554 with dated rows); 949 units. Each phase has a uniform-random arm (the MRT; the paper analyses '
                  '303 and 266 people; the file\'s random arms hold 197 and 266, so Phase I here is not the paper\'s full sample) and a reinforcement-learning arm (arm_policy "random" / "rl"). Units are phase:participant (2 ids '
                  'appear in both phases and are kept as separate units). t = days since the unit\'s first message day, plus the clock time '
                  'of the message. One prompt row per message day: arm = message category from the message code (ba = behavioral '
                  'activation, skills = other coping skills, ss = social support, none = "(No message sent.)" in Phase II), content = the '
                  'text, code = the native code (e.g. en-ht-skills-r-73: language, topic, category, r/nr = reflective or not, number), '
                  'window_of_day = 9-12 / 12-15 / 15-18 from the send time. prompted = a message was sent (always true in Phase I). '
                  'p_prompt: random arm Phase I 1.0 (category 0.5/0.5), Phase II 0.75 (four options 0.25 each, so P(any message) = 0.75); '
                  'p_window 1/3; p_prompt None in the RL arm (its daily choice probabilities are not in the data). '
                  'One report row per day: the mood question sent 3 hours after the message; answered = any reply; value = the first '
                  'number in the reply (1-9 scale; a few replies say 10 or 7.5, kept as written; text-only replies give value None); '
                  'latency = hours from the mood question (message time + 3 h) to the reply, Phase II only: in Phase I the reply time '
                  'lost its hour in the spreadsheet (only minutes:seconds survive), so latency is None there and latency_mod_hour = the latency modulo whole hours (reply minutes:seconds minus the send minutes:seconds; 46% fall within 10 minutes, so most replies come in the first hour). A measure row (construct '
                  'mood) carries each numeric reply. Phase I dates: Excel read day/month dates with day <= 12 as month/day; they are '
                  'swapped back (checked against the day-by-day sequence). Phase II has gaps of missing days, kept as gaps. 7 Phase II ids whose only row has no date are dropped; '
                  '127 days with no message logged (empty or NA) get prompted None; participant ids with stray spaces are normalized. Sanity: answer rate Phase II random arm 60.1% (paper 59.6%); Phase I random '
                  'arm 54.6% (paper 60.4% on 303 people). Phase II random arm mean mood by category: none 6.56, ba 6.61, skills 6.64, ss 6.62 (paper: no significant differences).')}
TAXONOMY = {'behaviors': {}, 'constructs': {}, 'crosswalk': {}}

CONVERT = r'''
import sys, csv, datetime, openpyxl
wb = openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True)
w = csv.writer(open(sys.argv[2], 'w', newline='', encoding='utf-8'))
w.writerow(['phase', 'participant', 'date_kind', 'date', 'arm', 'message', 'message_time', 'response', 'response_time'])
def s(v):
    if v is None: return ''
    if isinstance(v, datetime.datetime): return v.isoformat()
    if isinstance(v, datetime.time): return v.isoformat()
    return str(v)
for i, ws in enumerate(wb.worksheets):
    for j, r in enumerate(ws.iter_rows(values_only=True)):
        if j == 0: continue
        r = list(r)[:7] + [None] * max(0, 7 - len(r))
        if all(v is None for v in r): continue
        d = r[1]
        w.writerow([i + 1, s(r[0]), 'datetime' if isinstance(d, datetime.datetime) else ('str' if isinstance(d, str) else ''), s(d), s(r[2]), s(r[3]), s(r[4]), s(r[5]), s(r[6])])
'''

def fetch(raw):
    x, c = os.path.join(raw, 'StayWell_Mood_Data.xlsx'), os.path.join(raw, 'staywell.csv')
    if not os.path.exists(x):
        a = json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.osf.io/v2/files/{GUID}/', headers={'User-Agent': 'behavior-benchmarks'})))['data']
        with urllib.request.urlopen(urllib.request.Request(a['links']['upload'], headers={'User-Agent': 'behavior-benchmarks'})) as r, open(x + '.part', 'wb') as o:
            o.write(r.read())
        want = a['attributes'].get('extra', {}).get('hashes', {}).get('sha256')
        if want and hashlib.sha256(open(x + '.part', 'rb').read()).hexdigest() != want: raise SystemExit(f'{DS}: checksum differs')
        os.replace(x + '.part', x)
    if not os.path.exists(c):
        subprocess.run(['uv', 'run', '-q', '--python', '3.12', '--with', 'openpyxl', 'python', '-I', '-c', CONVERT, x, c + '.part'],
                       check=True, cwd=os.path.dirname(os.path.abspath(__file__)))
        os.replace(c + '.part', c)

def the_date(kind, s):
    if kind == 'str':
        d, m, y = s.strip().split('/'); return date(2000 + int(y) % 100, int(m), int(d))
    d = datetime.fromisoformat(s).date()
    return d

def hours(s):
    if not s or ':' not in s: return None
    h, m, sec = (s.split(':') + ['0'])[:3]; return int(h) + int(m) / 60 + float(sec) / 3600

def category(code):
    for k in ('skills', 'ba', 'ss', 'none'):
        if f'-{k}' in code: return k
    return None

def build(raw):
    with open(os.path.join(raw, 'staywell.csv'), newline='', encoding='utf-8') as f: data = list(csv.DictReader(f))
    days = []
    for r in data:
        if not r['date'] or r['date'] == 'NA': continue
        pid = re.sub(r'\s+', '', r['participant']); ph = int(r['phase'])
        d = the_date(r['date_kind'], r['date'])
        if ph == 1 and r['date_kind'] == 'datetime': d = date(d.year, d.day, d.month)   # Excel read d/m/yy as m/d when day <= 12
        days.append((f'phase{ph}:{pid}', ph, d, r))
    days.sort(key=lambda x: (x[0], x[2]))
    t0 = {}
    for u, _, d, _ in days: t0.setdefault(u, d)
    rows, asked = [], collections.Counter()
    P = {(1, 'random'): (1.0, {'ba': 0.5, 'skills': 0.5}), (2, 'random'): (0.75, {'ba': 0.25, 'skills': 0.25, 'ss': 0.25, 'none': 0.25})}
    for u, ph, d, r in days:
        for k in ('message', 'message_time', 'response', 'response_time'):
            if r[k].strip() in ('NA', 'nan'): r[k] = ''
        msg = r['message']; code, _, text = msg.partition('|'); cat = category(code) if msg else None
        mt = hours(r['message_time']); day = (d - t0[u]).days
        t = round(day + (mt or 0) / 24, 4) if mt is not None else day
        policy = {'Random': 'random', 'Reinforcement Learner': 'rl'}.get(r['arm'])
        pp, arms = P.get((ph, policy), (None, None))
        win = None if mt is None else '9-12' if mt < 12 else '12-15' if mt < 15 else '15-18' if mt < 18 else 'other'
        rows.append(ev(DS, DOMAIN, u, t, day, 'prompt', prompted=(cat != 'none') if msg else None, p_prompt=pp, arm=cat, p_arms=arms,
                       content=(text or None) if cat != 'none' else None, code=code or None, window_of_day=win, p_window=1 / 3 if policy == 'random' else None,
                       arm_policy=policy, phase=ph))
        resp = r['response'].strip(); answered = resp != ''
        m = re.search(r'\d+(\.\d+)?', resp); val = float(m.group()) if m else None
        if val is not None and val == int(val): val = int(val)
        lat = None
        if ph == 2 and answered and mt is not None and hours(r['response_time']) is not None:
            lat = hours(r['response_time']) - (mt + 3)
            if lat < -3: lat += 24                    # reply after midnight
            lat = round(lat, 3)
        extra = {}
        if ph == 1 and answered and mt is not None and hours(r['response_time']) is not None:   # only mm:ss of the reply survive
            extra['latency_mod_hour'] = round(((hours(r['response_time']) * 60 - (mt % 1) * 60) % 60) / 60, 3)
        rows.append(ev(DS, DOMAIN, u, round(t + 3 / 24, 4) if mt is not None else t, day, 'report', **extra, asked_by='bot', answered=answered,
                       latency=lat, value=val, within='mood question 3 hours after the message (text reply)', asked_index=asked[u],
                       arm_policy=policy, phase=ph))
        asked[u] += 1
        if val is not None:
            rows.append(ev(DS, DOMAIN, u, round(t + 3 / 24, 4) if mt is not None else t, day, 'measure', construct='mood',
                           instrument='daily text: rate your mood 1-9 (9 = best)', value=val, range=[1, 9]))
    return rows
