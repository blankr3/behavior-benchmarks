"""WEALTH EMA compliance (OSF registration u89v4): 626 adults in Ireland, Germany, France and Czechia, 9-day EMA protocol,
50,552 time-based and event-based (Fitbit-triggered) survey prompts, each marked completed (>= 2 items answered) or not."""
import collections, csv, hashlib, os, urllib.request
from schema import ev

DS, DOMAIN = 'wealth_ema', 'physical activity'
FILE = 'Wealth_EMA_compliance_OSF_database.csv'
URL = 'https://files.osf.io/v1/resources/u89v4/providers/osfstorage/6a992740ef5ce9f40d2a9c37'  # from api.osf.io/v2/registrations/u89v4/files/
SHA256 = '4b9cf338ebd73f9c82364c85d938cd7e5cb825cf1d373567bf7d218de6893007'               # as OSF lists it

META = {'name': DS, 'title': 'WEALTH: compliance with time- and event-based EMA prompts for physical behavior',
        'domain': DOMAIN, 'url': 'https://osf.io/u89v4',
        'citation': ('Bouchan J, Oppert J-M, Vetrovsky T, Hebestreit A, Donnelly A, Cardon G, Compernolle S, et al. Patterns of compliance '
                     'with ecological momentary assessment for physical behavior in adults: the WEALTH project. OSF registration u89v4 (2026).'),
        'license': 'none stated', 'redistribute': False, 'access': 'open download (OSF registration)', 'people': 626,
        'design': 'observational EMA (time-based random prompts 7/day + event-based prompts triggered by Fitbit-detected sitting or walking)',
        'has': {'intention': False, 'behavior': False, 'report': True, 'prompt': False, 'measure': False, 'turn': False},
        'notes': ('One report row per survey prompt, in the order given by QUESTIONNAIRE COUNT (seq, and asked_index = count - 1). '
                  'answered = COMPLIANCE == "Completed", which the authors define as >= 2 items answered (a partly answered survey counts). '
                  'The file has no dates or clock times: only DAY PERIOD (Morning, Afternoon, Evening, Night), WEEK PERIOD (weekday/weekend), '
                  'SURVEY TYPE (Time-based = random, Event-based = triggered by 20 min uninterrupted sitting, max 4/day, or 5 min walking/'
                  'running, max 3/day each; which trigger is not recorded) and SMARTPHONE MODEL (ios/android), all kept on the row. '
                  'So t = None. day_inferred is a reconstruction, not data: a new day starts when the day period goes back (e.g. Evening -> '
                  'Morning, Night counted as the end of a day) or the week period changes; days with no prompts in a later period than the day '
                  'before merge, so it finds ~7 days for most people against a 9-day protocol. Prompt counts differ by person (49-98); '
                  'prompts a person never received are not in the file, and self-initiated surveys are not included. The survey answers '
                  '(activity, affect, place, company) are not in this file, so value is None.')}
TAXONOMY = {'behaviors': {}, 'constructs': {}, 'crosswalk': {}}

def fetch(raw):
    p = os.path.join(raw, FILE)
    if not os.path.exists(p):
        urllib.request.urlretrieve(URL, p + '.part')
        if hashlib.sha256(open(p + '.part', 'rb').read()).hexdigest() != SHA256: raise SystemExit(f'{DS}: checksum differs from OSF listing')
        os.replace(p + '.part', p)

ORDER = {'Morning': 0, 'Afternoon': 1, 'Evening': 2, 'Night': 3}

def build(raw):
    by = collections.defaultdict(list)
    with open(os.path.join(raw, FILE), newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f): by[r['ID']].append(r)
    rows = []
    for u, rs in by.items():
        rs.sort(key=lambda r: int(r['QUESTIONNAIRE COUNT']))
        day, prev = 0, None
        for i, r in enumerate(rs):
            if prev is not None and (ORDER[r['DAY PERIOD']] < ORDER[prev['DAY PERIOD']] or r['WEEK PERIOD'] != prev['WEEK PERIOD']): day += 1
            prev = r
            rows.append(ev(DS, DOMAIN, u, None, int(r['QUESTIONNAIRE COUNT']), 'report', asked_by='app', answered=r['COMPLIANCE'] == 'Completed',
                           latency=None, value=None, within='the survey window (length not given)', asked_index=i,
                           survey_type='time-based' if r['SURVEY TYPE'] == 'Time-based' else 'event-based', day_period=r['DAY PERIOD'].lower(),
                           week_period=r['WEEK PERIOD'], phone=r['SMARTPHONE MODEL'], day_inferred=day))
    return rows
