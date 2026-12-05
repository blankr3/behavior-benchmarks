"""SAVINGS trial (Patel, Rotaru, Schmidtke, Judah, Melkonyan, Vlaev): 224 university students (Warwick, UK; Monash, Australia)
randomized 1:1:1 to a goal-setting intervention, a habit intervention or control for 12 weeks, evaluated on their bank transactions."""
import collections, csv, hashlib, json, os, urllib.request
from datetime import date
from schema import ev

DS, DOMAIN = 'savings_trial', 'personal finance'
API = 'https://data.mendeley.com/public-api/datasets/3knnrb8x6d'
FILES = {'SAVINGSTrial.csv': 'SAVINGSTrial.csv', 'README.md': 'README.md'}
ARMS = {'1': 'control', '2': 'habit', '3': 'goal-setting'}

META = {'name': DS, 'title': 'SAVINGS trial: goal-setting vs habit intervention vs control on students\' spending, from bank transactions',
        'domain': DOMAIN, 'url': 'https://data.mendeley.com/datasets/3knnrb8x6d/1',
        'citation': ('Patel K, Rotaru K, Schmidtke K, Judah G, Melkonyan T, Vlaev I. SAVINGS Trial. Mendeley Data, v1 (2023). '
                     'doi:10.17632/3knnrb8x6d.1'),
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download (Mendeley Data)', 'people': 224,
        'design': 'RCT, 3 arms (goal-setting, habit, control), 1:1:1 blocked randomization, 12 weeks',
        'has': {'intention': False, 'behavior': True, 'report': False, 'prompt': True, 'measure': False, 'turn': False},
        'notes': ('University students at Warwick (UK, site 1, GBP; 84 people) and Monash (Australia, site 0, AUD; 140 people) shared '
                  'anonymized transaction histories for the 12-week trial. Arms (group): 1 control 85, 2 habit 67, 3 goal-setting 72. '
                  'One prompt row per person at study day 0: arm, prompted = assigned an intervention (habit or goal-setting), p_prompt = '
                  'the observed share of that arm (allocation was 1:1:1 in blocks, so the shares are the realized ones), p_arms = all '
                  'three; tool_uses = the dataset\'s toolusage (how often the person used their intervention tool; 0 for all control '
                  'people, and 0 for 40 of 72 goal-setting and 4 of 67 habit people). The intervention materials (which goals, which '
                  'habits) are not in the data, so there are no intention rows. t = days since the person\'s first row: the study day '
                  '(days column, 0 = the person\'s start; 168 transactions in month 1 have negative days, up to -307, i.e. history from '
                  'before the start; one person\'s reach back to -307 and are kept only from day -31) is shifted so t starts at 0; study_day keeps the original. Daily behavior rows for every day from the '
                  'person\'s first to last transaction (days without transactions = 0): finance.spending = sum of outgoing amounts, '
                  'finance.transactions_out = number of outgoing transactions, finance.income = sum of incoming amounts, in the site\'s '
                  'currency (unit_of_measure says which). Outgoing includes rent, tuition and transfers to other accounts (including any '
                  'savings account): the data cannot tell spending from saving transfers, and the transaction text (summary: merchant '
                  'names) is left out of the rows. The amount column is used as is; debit/credit disagree with it on 311 rows (rounding '
                  'and a few odd credits). The balance column (missing on 6,001 rows) is not converted. File is latin-1 encoded. Age, sex '
                  '(1/2, coding not documented), degree level and year of study are on the prompt row.')}
TAXONOMY = {'behaviors': {'finance.spending': 'money going out of the person\'s bank account in the window (transactions; site currency)',
                          'finance.transactions_out': 'number of outgoing bank transactions in the window',
                          'finance.income': 'money coming into the person\'s bank account in the window (transactions; site currency)'},
            'constructs': {}, 'crosswalk': {}}

def fetch(raw):
    if all(os.path.exists(os.path.join(raw, f)) for f in FILES.values()): return
    d = json.load(urllib.request.urlopen(urllib.request.Request(API, headers={'User-Agent': 'behavior-benchmarks'})))
    for f in d['files']:
        out = FILES.get(f['filename'])
        if not out or os.path.exists(os.path.join(raw, out)): continue
        p = os.path.join(raw, out); c = f['content_details']
        with urllib.request.urlopen(urllib.request.Request(c['download_url'], headers={'User-Agent': 'behavior-benchmarks'})) as r, open(p + '.part', 'wb') as o:
            o.write(r.read())
        if hashlib.sha256(open(p + '.part', 'rb').read()).hexdigest() != c['sha256_hash']: raise SystemExit(f'{DS}: {out} checksum differs')
        os.replace(p + '.part', p)

def build(raw):
    with open(os.path.join(raw, 'SAVINGSTrial.csv'), newline='', encoding='latin-1') as f: data = list(csv.DictReader(f))
    person, days = {}, collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0, 0.0]))
    for r in data:
        u = r['id']; person.setdefault(u, r); d = int(r['days']); a = float(r['amount'])
        if d < -31: continue                           # one person's history reaches back to day -307 (sparse); kept from day -31 on
        x = days[u][d]
        if a < 0: x[0] += -a; x[1] += 1
        else: x[2] += a
    n_arm = collections.Counter(p['group'] for p in person.values()); n = len(person)
    p_arms = {ARMS[g]: round(k / n, 4) for g, k in sorted(n_arm.items())}
    def opt(s): return int(s) if s not in ('', 'NA') else None
    rows = []
    for u, p in sorted(person.items()):
        ds = days[u]; lo, hi = min(min(ds), 0), max(ds); cur = 'GBP' if p['site'] == '1' else 'AUD'
        arm = ARMS[p['group']]
        rows.append(ev(DS, DOMAIN, u, -lo, 0, 'prompt', prompted=arm != 'control', p_prompt=p_arms[arm], arm=arm, p_arms=p_arms,
                       tool_uses=opt(p['toolusage']), site='Warwick' if p['site'] == '1' else 'Monash', currency=cur, age=opt(p['age']),
                       sex=opt(p['sex']), degree=opt(p['degree']), year_of_study=opt(p['yr']), study_day=0))
        first = min(ds)
        for d in range(first, hi + 1):
            s, k, inc = ds.get(d, (0.0, 0, 0.0)); t = d - lo
            rows.append(ev(DS, DOMAIN, u, t, 1, 'behavior', behavior='finance.spending', value=round(s, 2), unit_of_measure=cur, source='log', window='day', study_day=d))
            rows.append(ev(DS, DOMAIN, u, t, 2, 'behavior', behavior='finance.transactions_out', value=k, unit_of_measure='transactions', source='log', window='day', study_day=d))
            rows.append(ev(DS, DOMAIN, u, t, 3, 'behavior', behavior='finance.income', value=round(inc, 2), unit_of_measure=cur, source='log', window='day', study_day=d))
    return rows
