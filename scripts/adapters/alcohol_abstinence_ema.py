"""Waters et al. 2020: 43 alcohol-dependent outpatients trying to stay abstinent carried a PDA for 4 weeks: three random assessments
a day plus a self-started assessment whenever tempted to drink (craving, temptation, stress, abstinence motivation, affect)."""
import collections, csv, hashlib, json, os, subprocess, urllib.request
from datetime import datetime
from schema import ev

DS, DOMAIN = 'alcohol_abstinence_ema', 'alcohol reduction'
API = 'https://data.mendeley.com/public-api/datasets/x4dwgtnmny'
META = {'name': DS, 'title': 'Alcohol-dependent outpatients trying to stay abstinent: 4 weeks of random and temptation-triggered EMA',
        'domain': DOMAIN, 'url': 'https://data.mendeley.com/datasets/x4dwgtnmny/1',
        'citation': ('Waters AJ, Schoenmakers TM, Snelleman M, Szeto EH, Franken IHA, Hendriks VM, van de Mheen D. Affect, motivation, '
                     'temptation, and drinking among alcohol-dependent outpatients trying to maintain abstinence: An Ecological Momentary '
                     'Assessment study. Drug and Alcohol Dependence 206, 107626 (2020). Data: Mendeley Data doi:10.17632/x4dwgtnmny.1'),
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download (Mendeley Data)', 'people': 43,
        'design': 'observational EMA (3 random prompts a day for 4 weeks, plus event-contingent temptation entries)',
        'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': False, 'measure': True, 'turn': False},
        'notes': ('Dutch outpatients in treatment for alcohol dependence (2013-2014) whose treatment goal was abstinence. The shared file '
                  '(dad1.sas7bdat) has the assessments only; drinking is a per-person flag: anydrinker 1 = drank at least once during '
                  'the 4 weeks (lapser, 14), 0 = abstinent throughout (27), missing for 2. Per-day drinking is NOT in the file. So: one '
                  'intention per person at t = 0, behavior alcohol.abstinent, target 1, horizon deadline, due_t = the person\'s last '
                  'study day, set_by coach (abstinence was the treatment goal; the paper calls them patients trying to maintain '
                  'abstinence), and one behavior row alcohol.abstinent at the last study day, value 1 - anydrinker, window "whole EMA '
                  'period" (none for the 2 without the flag); enacted = abstinent throughout. t = days since midnight of the first '
                  'assessment day, with clock time from STARTED_ASS. Random assessments (AssessmentType 1, 1,870) -> inferred report rows: '
                  'three asks per study day (day 1..the person\'s last day in the file), answered for as many as were completed that day '
                  '(capped at 3; 3 person-days had 4-5); ask times are placeholders (10:00, 15:00, 20:00), latency unknown. Temptation '
                  'assessments (AssessmentType 2, 150, entered by the person when tempted) -> opportunity rows (available True, planned '
                  'False, trigger "temptation"): moments a lapse could happen. Every assessment gives measures: craving (1-7), temptation '
                  '(mean of 2 items, 1-7; temptation_3_rev 1-5 on the row), perceived_stress (mean of 2 items, 1-5), abstinence_motivation '
                  '(1-7), negative_affect and positive_affect (PANAS short forms, 1-5); item wordings are not in the data. assessment = '
                  'random / temptation on each measure row. Sanity: 14 lapsers and 27 abstainers (paper: 14 and 27); random-assessment '
                  'answer rate over inferred asks 58%.')}
TAXONOMY = {'behaviors': {'alcohol.abstinent': 'no alcohol at all in the window (1/0)'},
            'constructs': {'craving': 'momentary urge or craving to use a substance (drink, smoke), EMA',
                           'temptation': 'momentary temptation to drink or use, EMA',
                           'abstinence_motivation': 'how motivated the person is to stay abstinent / not lapse, EMA'},
            'crosswalk': {}}

CONVERT = r'''
import sys, pandas as pd
d = pd.read_sas(sys.argv[1], encoding='latin-1')
for c in ('STARTED_ASS', 'END_ASS'): d[c] = d[c].dt.strftime('%Y-%m-%d %H:%M:%S')
d.to_csv(sys.argv[2], index=False)
'''

def fetch(raw):
    p, c = os.path.join(raw, 'dad1.sas7bdat'), os.path.join(raw, 'dad1.csv')
    if not os.path.exists(p):
        d = json.load(urllib.request.urlopen(urllib.request.Request(API, headers={'User-Agent': 'behavior-benchmarks'})))
        f = next(x for x in d['files'] if x['filename'] == 'dad1.sas7bdat')['content_details']
        with urllib.request.urlopen(urllib.request.Request(f['download_url'], headers={'User-Agent': 'behavior-benchmarks'})) as r, open(p + '.part', 'wb') as o:
            o.write(r.read())
        if hashlib.sha256(open(p + '.part', 'rb').read()).hexdigest() != f['sha256_hash']: raise SystemExit(f'{DS}: checksum differs')
        os.replace(p + '.part', p)
    if not os.path.exists(c):
        subprocess.run(['uv', 'run', '-q', '--python', '3.12', '--with', 'pandas', 'python', '-I', '-W', 'ignore', '-c', CONVERT, p, c + '.part'],
                       check=True, cwd=os.path.dirname(os.path.abspath(__file__)))
        os.replace(c + '.part', c)

def num(s):
    try:
        v = float(s); return None if v != v else v
    except (TypeError, ValueError): return None

def mean(*xs):
    xs = [x for x in xs if x is not None]; return round(sum(xs) / len(xs), 3) if xs else None

def build(raw):
    with open(os.path.join(raw, 'dad1.csv'), newline='', encoding='utf-8') as f: data = list(csv.DictReader(f))
    by = collections.defaultdict(list)
    for r in data: by[str(int(float(r['subject'])))].append(r)
    rows = []
    for u, xs in sorted(by.items(), key=lambda x: int(x[0])):
        xs.sort(key=lambda r: r['STARTED_ASS'])
        t0 = datetime.fromisoformat(xs[0]['STARTED_ASS']).replace(hour=0, minute=0, second=0)
        d0 = int(float(xs[0]['day']))                                   # study day of the first assessment (1 for all but one)
        last = max(int(float(r['day'])) for r in xs)
        E = lambda t, seq, kind, **k: rows.append(ev(DS, DOMAIN, u, t, seq, kind, **k))
        drank = num(xs[0]['anydrinker'])
        E(0, 0, 'intention', behavior='alcohol.abstinent', target=1, unit_of_measure='abstinent (1/0)', horizon='deadline', due_t=last - d0 + 1,
          set_by='coach', cue=None, text='maintain abstinence (treatment goal)')
        if drank is not None:
            E(last - d0 + 1, 99999, 'behavior', behavior='alcohol.abstinent', value=int(1 - drank), unit_of_measure='abstinent (1/0)', source='self',
              window='whole EMA period')
        done = collections.Counter()
        for i, r in enumerate(xs, 1):
            t = round((datetime.fromisoformat(r['STARTED_ASS']) - t0).total_seconds() / 86400, 4)
            kind = 'random' if r['AssessmentType'] in ('1', '1.0') else 'temptation'
            if kind == 'random': done[int(float(r['day']))] += 1
            else: E(t, i, 'opportunity', available=True, planned=False, trigger='temptation')
            for con, inst, v, rg in (('craving', 'craving, 1 item', num(r['craving_1']), [1, 7]),
                                     ('temptation', 'temptation, mean of 2 items', mean(num(r['temptation_1']), num(r['temptation_2'])), [1, 7]),
                                     ('perceived_stress', 'stress, mean of 2 items', mean(num(r['stress_1']), num(r['stress_2'])), [1, 5]),
                                     ('abstinence_motivation', 'motivation to stay abstinent, 1 item', num(r['motivation_1']), [1, 7]),
                                     ('negative_affect', 'PANAS negative affect (short form, mean)', num(r['panas_na']), [1, 5]),
                                     ('positive_affect', 'PANAS positive affect (short form, mean)', num(r['panas_pa']), [1, 5])):
                if v is not None:
                    extra = {'temptation_3_rev': num(r['temptation_3_rev'])} if con == 'temptation' else {}
                    E(t, i, 'measure', construct=con, instrument=f'EMA ({kind} assessment): {inst}', value=v, range=rg, assessment=kind, **extra)
        n = 0
        for d in range(d0, last + 1):
            for k, h in enumerate((10, 15, 20)):
                E(d - d0 + h / 24, 1000 + 3 * d + k, 'report', asked_by='app', answered=k < done[d], latency=None, value=None,
                  within='random PDA assessment (ask inferred: 3 a day)', asked_index=n, inferred=True); n += 1
    return rows
