"""EMASENS (Perski et al. 2024): 38 adult smokers attempting to quit answered 16 hourly EMAs a day for 10 days (lapses, craving,
motivation, confidence, mood, context) while wearing a Fitbit."""
import collections, csv, hashlib, json, os, subprocess, urllib.request, zipfile
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from schema import ev

DS, DOMAIN = 'smoking_lapse_ema', 'smoking cessation'
REC = 'https://zenodo.org/api/records/12532026'
URL = 'https://zenodo.org/api/records/12532026/files/OlgaPerski/EMASENS_ML-v2.0.0.zip/content'
META = {'name': DS, 'title': 'EMASENS: 16 hourly EMAs a day for 10 days during a quit attempt (lapses, craving, motivation, context)',
        'domain': DOMAIN, 'url': 'https://doi.org/10.5281/zenodo.12532026',
        'citation': ('Perski O, Li K, Pontikos N, Simons D, Goldstein SP, Naughton F, Brown J. Supervised machine learning to predict '
                     'smoking lapses from Ecological Momentary Assessments and sensor data: Implications for just-in-time adaptive '
                     'intervention development. PLOS Digital Health 3(8), e0000594 (2024). Data and code: Zenodo doi:10.5281/zenodo.12532026'),
        'license': 'CC-BY-4.0', 'redistribute': True, 'access': 'open download (Zenodo)', 'people': 38,
        'design': 'observational EMA (16 hourly prompts a day for 10 days, plus a lapse button) during a quit attempt',
        'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': False, 'measure': True, 'turn': False},
        'notes': ('UK adult smokers attempting to stop (2022-2023), 38 in the shared analytic sample (people with >= 60% of EMAs answered). '
                  'Source file: data/analytic_sample_1.rds (6,124 rows; converted to csv in fetch()). Its EMA items carry the suffix _imp: '
                  'missed EMAs (EMA_date_time missing, 1,402 rows) were filled by the authors with a Kalman filter. Here only ANSWERED '
                  'EMAs give behavior and measure rows; imputed values are not used (note: the paper\'s "6,124 EMAs, 6.9% lapses" counts '
                  'imputed rows; the authors\' script also fills calm_imp from the excited item, so calm is left out). '
                  'Rows with no EMA_number are entries from the lapse button (self-started; treated as answered, not an ask). '
                  't = days since midnight of the person\'s first prompt day, on the file\'s clock (EMA_date, EMA_hour and EMA_date_time all read as UTC, as the authors\' code joins them; UK summer time would put prompts an hour later on the wall clock); prompts at the scheduled hour '
                  '(EMA_date + EMA_hour; most people 7:00-22:00, a few set half hours), answers at their own time. '
                  'Report rows: one per scheduled hourly prompt (160 per person; a few people have extra rows), answered = an answer '
                  'was logged; latency = hours from the scheduled hour to the answer (from EMA_date_time; can be slightly negative for '
                  'people whose prompts came at half hours). Intention: one per prompted person-day, behavior smoking.abstinent, target 1, '
                  'horizon day, set_by self (they were attempting to stop; their own stage varied: motivation_to_stop is on the row). '
                  'Behavior smoking.abstinent per study day = 0 if any answered EMA or button entry that day reported a lapse, 1 if at '
                  'least one EMA was answered and none did, no row if nothing was answered. smoking.lapse per answered EMA (1 = smoked '
                  'since the last prompt, window "since the previous prompt"). Measures per answered EMA (0-10 items): craving, '
                  'abstinence_motivation, self_efficacy (confidence to stay abstinent), perceived_stress (stressed), and mood items '
                  'happy, sad, anxious, irritable, bored, excited, enthusiastic, contented as construct mood_item with the item name in '
                  'instrument. Context (location, activity, social context, alcohol, caffeine, nicotine use, pain) is not converted. '
                  'Heart rate and steps: the raw Fitbit data are not shared (ethics); analytic_sample_2.rds only holds window features '
                  '(slopes, SDs, min/max of heart rate and steps over 1-3 hours), not converted. Baseline cigarettes per day, sex, age '
                  'are on the intention rows.')}
TAXONOMY = {'behaviors': {'smoking.abstinent': 'no smoking at all in the window (1/0)',
                          'smoking.lapse': 'smoked (any puff / cigarette) in the window (1/0, self-report)'},
            'constructs': {'mood_item': 'a single momentary mood adjective rating (the item is named in instrument), EMA'},
            'crosswalk': {}}

CONVERT = r'''
import sys, rdata
d = rdata.read_rds(sys.argv[1])
cols = ['id', 'age', 'sex', 'cpd', 'motivation_to_stop', 'EMA_id', 'EMA_date', 'EMA_hour', 'EMA_number', 'study_day', 'EMA_date_time',
        'lapse_event_imp', 'craving_imp', 'motivation_imp', 'confidence_imp', 'stressed_imp', 'happy_imp', 'sad_imp', 'anxious_imp',
        'irritable_imp', 'bored_imp', 'excited_imp', 'enthusiastic_imp', 'contented_imp']
d[cols].to_csv(sys.argv[2], index=False)
'''
MOOD = ('happy', 'sad', 'anxious', 'irritable', 'bored', 'excited', 'enthusiastic', 'contented')

def fetch(raw):
    z, c = os.path.join(raw, 'EMASENS_ML-v2.0.0.zip'), os.path.join(raw, 'analytic_sample_1.csv')
    if not os.path.exists(z):
        meta = json.load(urllib.request.urlopen(urllib.request.Request(REC, headers={'User-Agent': 'behavior-benchmarks'})))
        want = meta['files'][0]['checksum']                       # 'md5:...'
        with urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'behavior-benchmarks'})) as r, open(z + '.part', 'wb') as o:
            o.write(r.read())
        if want.startswith('md5:') and hashlib.md5(open(z + '.part', 'rb').read()).hexdigest() != want[4:]: raise SystemExit(f'{DS}: checksum differs')
        os.replace(z + '.part', z)
    if not os.path.exists(c):
        rds = os.path.join(raw, 'analytic_sample_1.rds')
        with zipfile.ZipFile(z) as zz:
            name = next(n for n in zz.namelist() if n.endswith('data/analytic_sample_1.rds'))
            open(rds, 'wb').write(zz.read(name))
        subprocess.run(['uv', 'run', '-q', '--python', '3.12', '--with', 'rdata', '--with', 'pandas', 'python', '-I', '-W', 'ignore', '-c', CONVERT, rds, c + '.part'],
                       check=True, cwd=os.path.dirname(os.path.abspath(__file__)))
        os.replace(c + '.part', c)

def num(s):
    try:
        v = float(s); return None if v != v else v
    except (TypeError, ValueError): return None

def build(raw):
    london = ZoneInfo('Europe/London')
    with open(os.path.join(raw, 'analytic_sample_1.csv'), newline='', encoding='utf-8') as f: data = list(csv.DictReader(f))
    by = collections.defaultdict(list)
    for r in data: by[r['id']].append(r)
    rows = []
    for u, xs in sorted(by.items(), key=lambda x: int(x[0][1:])):
        d0 = min(int(num(r['EMA_date'])) for r in xs)                    # days since 1970 (local date)
        E = lambda t, seq, kind, **k: rows.append(ev(DS, DOMAIN, u, t, seq, kind, **k))
        day_lapse, day_any = collections.defaultdict(int), set()
        asked = 0; sched_days = set()
        xs.sort(key=lambda r: (num(r['EMA_date']), num(r['EMA_hour']), num(r['EMA_number']) is None))
        p = xs[0]
        for i, r in enumerate(xs):
            ans_ts = num(r['EMA_date_time'])
            ans = datetime.fromtimestamp(ans_ts, timezone.utc) if ans_ts is not None else None
            sched = num(r['EMA_date']) - d0 + num(r['EMA_hour']) / 24
            button = num(r['EMA_number']) is None
            if not button: sched_days.add(int(sched))
            t = round(((ans.date().toordinal() - datetime(1970, 1, 1).toordinal() - d0) + (ans.hour * 3600 + ans.minute * 60 + ans.second) / 86400), 4) if ans else round(sched, 4)
            if not button:
                lat = round((t - sched) * 24, 3) if ans else None
                E(round(sched, 4), i, 'report', asked_by='app', answered=ans is not None, latency=lat, value=None,
                  within='hourly EMA (next prompt an hour later)', asked_index=asked, study_day=int(r['study_day'])); asked += 1
            if ans is None: continue
            day = int(t); day_any.add(day)
            lapse = int(num(r['lapse_event_imp']))
            day_lapse[day] += lapse
            E(t, i, 'behavior', behavior='smoking.lapse', value=lapse, unit_of_measure='lapse (1/0)', source='self',
              window='lapse button entry' if button else 'since the previous prompt')
            if button: continue
            for con, col, inst in (('craving', 'craving', 'craving, 0-10'), ('abstinence_motivation', 'motivation', 'motivation to stay abstinent, 0-10'),
                                   ('self_efficacy', 'confidence', 'confidence to stay abstinent, 0-10'), ('perceived_stress', 'stressed', 'stressed, 0-10')):
                v = num(r[col + '_imp'])
                if v is not None: E(t, i, 'measure', construct=con, instrument=f'hourly EMA: {inst}', value=v, range=[0, 10])
            for m in MOOD:
                v = num(r[m + '_imp'])
                if v is not None: E(t, i, 'measure', construct='mood_item', instrument=f'hourly EMA mood item: {m}, 0-10', value=v, range=[0, 10])
        for day in sorted(sched_days | day_any):
            E(day, -1, 'intention', behavior='smoking.abstinent', target=1, unit_of_measure='abstinent (1/0)', horizon='day', set_by='self', cue=None,
              text='quit attempt: no smoking', cigarettes_per_day_baseline=num(p['cpd']), sex=p['sex'], age=num(p['age']), motivation_to_stop=p['motivation_to_stop'])
            if day not in day_any: continue
            E(day + 0.999, 100000, 'behavior', behavior='smoking.abstinent', value=int(day_lapse[day] == 0), unit_of_measure='abstinent (1/0)', source='self', window='day')
    return rows
