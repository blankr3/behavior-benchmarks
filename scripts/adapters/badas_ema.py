"""BADAS-EMA (O'Rourke, Sixsmith et al.): 50 adults with bipolar disorder answered smartphone questionnaires twice a day for 3-14
months (morning: symptoms, sleep quality, medication adherence; afternoon/evening: symptoms, the day's significant event), GPS-stamped."""
import collections, csv, os, urllib.request
from datetime import datetime
from schema import ev

DS, DOMAIN = 'badas_ema', 'mental health'
URL = 'https://dataverse.harvard.edu/api/access/datafile/14081580'
META = {'name': DS, 'title': 'BADAS-EMA: twice-daily smartphone EMA of mood symptoms, sleep, medication adherence and GPS in bipolar disorder',
        'domain': DOMAIN, 'url': 'https://doi.org/10.7910/DVN/BBJJPC',
        'citation': ("O'Rourke N. BADAS - EMA. Harvard Dataverse (2025), doi:10.7910/DVN/BBJJPC. Methods: O'Rourke N, Sixsmith A, BADAS Study "
                     'Team. Ecological momentary assessment of mood and movement with bipolar disorder over time: participant recruitment and '
                     'efficacy of study methods. International Journal of Methods in Psychiatric Research 30(4), e1895 (2021).'),
        'license': 'CC0-1.0', 'redistribute': True, 'access': 'open download (Harvard Dataverse)', 'people': 49,
        'design': 'observational EMA (twice-daily random prompts within self-chosen windows, plus voluntary entries), 2-435 days',
        'has': {'intention': False, 'behavior': True, 'report': True, 'prompt': False, 'measure': True, 'turn': False},
        'notes': ('Adults with bipolar disorder (Israel/Canada, 2017-2019) in the BADAS study; the file has 49 people (RESPID) and 9,676 '
                  'completed questionnaires. Only completed questionnaires are in the data (sent prompts are not logged): each person was '
                  'prompted once in an a.m. and once in a p.m. window they had named as available, up to 3 times within 30 minutes, and '
                  'could also answer unprompted (PROMPTED 1 = prompted, 2 = voluntary: read from the counts, 70% / 30%, not documented). '
                  't = days since midnight of the person\'s first questionnaire day, with clock time. Report rows are INFERRED: two asks per day (a.m., '
                  'p.m.) for every day from the person\'s first to last questionnaire; answered = a questionnaire of that type that day '
                  '(type from content: a.m. ones carry SLEEP/ADHERE, p.m. ones carry EVENT; 297 questionnaires with neither are not used '
                  'for asks), answered_prompted = at least one of them was a prompted one; inferred asks sit at 9:00 (a.m.) and 18:00 (p.m.) as placeholders. Answer rate 59% a.m., 61% p.m. (44% / 46% counting prompted answers only). Schedule pauses and changes are not in the data, '
                  'so inferred non-answers include days the person was not being asked. The study\'s own compliance (COMPLY) = '
                  'questionnaires per day of participation (TALLY / DURATION), kept on each person\'s first report row. '
                  'Behavior medication.taken = 1 when ADHERE = 0, else 0 (morning item; the coding 0/1/2 is NOT documented: 0 is the '
                  'answer on 88% of mornings and goes with the lowest symptom and best sleep scores, so 0 is read as "took as '
                  'prescribed"; native value kept in adhere_native; 1 person answers 1 on every morning). mobility.gps_distance_km = '
                  'KILOMETE, read as km from the person\'s estimated home at the questionnaire (undocumented; up to 7,700 km on travel, '
                  'TRAVEL flag kept); -99 (142 rows) left out; DISTANCE (= KILOMETE / SPAN) is not converted. Measures (BDSx, 20 adjectives '
                  'rated 0-2): depressive_symptoms (DEPRESS, 0-20 = cognitive + somatic), manic_symptoms (MANIA, 0-20 = affrontive + '
                  'elation), subscales in instrument text, CLINDEP / CLINMAN / MIXED flags on the row; sleep_quality (SLEEP, 0-4, morning; '
                  'direction undocumented). The p.m. event items (EVENT type, SIGNIFIC, IMPACT, CONTROL: non-integer values, apparently '
                  'rescaled) and partner fields (COUPLE) are not converted. Sex (1/2) is on measure rows. Sanity: 9,676 questionnaires / '
                  '49 people = 197 each (paper: 196, range 3-543); mean questionnaires per day of participation 1.4 (paper: 1.4).')}
TAXONOMY = {'behaviors': {'medication.taken': 'took medication as prescribed in the period asked about (1/0, self-report)',
                          'mobility.gps_distance_km': 'distance from the person\'s home at a GPS-stamped moment, km (phone GPS)'},
            'constructs': {'manic_symptoms': 'hypo/manic symptom severity (e.g. BDSx mania items), EMA'},
            'crosswalk': {}}

def fetch(raw):
    p = os.path.join(raw, 'badas_ema.tab')
    if os.path.exists(p): return
    with urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'behavior-benchmarks'})) as r, open(p + '.part', 'wb') as o:
        o.write(r.read())
    os.replace(p + '.part', p)

def num(s):
    try:
        v = float(s); return None if v == -99 else v
    except (TypeError, ValueError): return None

def build(raw):
    with open(os.path.join(raw, 'badas_ema.tab'), newline='', encoding='utf-8') as f: data = list(csv.DictReader(f, delimiter='\t'))
    by = collections.defaultdict(list)
    for r in data: by[r['RESPID']].append((datetime.fromisoformat(r['TIME'].strip('"')), r))
    rows = []
    for u, xs in sorted(by.items()):
        xs.sort(key=lambda x: x[0]); t0 = xs[0][0].replace(hour=0, minute=0, second=0)
        did = collections.defaultdict(lambda: [False, False])        # (day, am/pm) -> [any, prompted]
        for seq, (when, r) in enumerate(xs):
            t = round((when - t0).total_seconds() / 86400, 4); day = int(t)
            E = lambda kind, **k: rows.append(ev(DS, DOMAIN, u, t, seq, kind, **k))
            kind = 'am' if r['SLEEP'] != '' or r['ADHERE'] != '' else 'pm' if r['EVENT'] != '' else None
            if kind:
                d = did[(day, kind)]; d[0] = True; d[1] = d[1] or r['PROMPTED'] == '1'
            sx = {'prompted': r['PROMPTED'] == '1', 'sex': int(r['SEX'])}
            E('measure', construct='depressive_symptoms', instrument=f'BDSx depression (10 items 0-2; cognitive {r["COGNITIV"]}, somatic {r["SOMATIC"]})',
              value=num(r['DEPRESS']), range=[0, 20], clinical_depression=num(r['CLINDEP']), mixed=num(r['MIXED']), questionnaire=kind, **sx)
            E('measure', construct='manic_symptoms', instrument=f'BDSx hypo/mania (10 items 0-2; affrontive {r["AFFRONT"]}, elation {r["ELATE"]})',
              value=num(r['MANIA']), range=[0, 20], clinical_mania=num(r['CLINMAN']), questionnaire=kind, **sx)
            if num(r['SLEEP']) is not None:
                E('measure', construct='sleep_quality', instrument='morning item: sleep quality, 0-4 (wording not published)', value=num(r['SLEEP']), range=[0, 4], **sx)
            if r['ADHERE'] != '':
                E('behavior', behavior='medication.taken', value=int(r['ADHERE'] == '0'), unit_of_measure='took as prescribed (1/0)', source='self',
                  window='since the last morning report (morning item)', adhere_native=int(r['ADHERE']))
            if num(r['KILOMETE']) is not None:
                E('behavior', behavior='mobility.gps_distance_km', value=round(num(r['KILOMETE']), 4), unit_of_measure='km', source='sensor',
                  window='moment of the questionnaire', travel=r['TRAVEL'] == '1')
        last = int((xs[-1][0] - t0).total_seconds() // 86400); n = 0
        for day in range(0, last + 1):
            for i, kind in enumerate(('am', 'pm')):
                a, p = did.get((day, kind), (False, False))
                extra = {'study_compliance': num(xs[0][1]['COMPLY'])} if n == 0 else {}
                rows.append(ev(DS, DOMAIN, u, day + (0.375 if kind == 'am' else 0.75), 10000 + 2 * day + i, 'report', asked_by='app', answered=a,
                               latency=None, value=None, within=f'{kind} questionnaire that day (ask inferred)', asked_index=n,
                               answered_prompted=p, questionnaire=kind, inferred=True, **extra))
                n += 1
    return rows
