"""Stress R01 (Columbia): a year of Fitbit exercise bouts and 5 daily EMAs (morning self-prediction of exercise, 3 random stress
prompts, evening report), with baseline and monthly questionnaires."""
import csv, json, os, urllib.request
from datetime import date
from schema import ev

DS, DOMAIN = 'stress_r01', 'physical activity'
META = {'name': DS, 'title': 'Ecological Link of Psychosocial Stress to Exercise (Stress R01): a year of daily exercise intentions, Fitbit and stress EMA',
        'domain': DOMAIN, 'url': 'https://osf.io/kmszn',
        'citation': ('Burg MM, Schwartz JE, Kronish IM, Diaz KM, Alcantara C, Duer-Hefele J, Davidson KW (2017). Does stress result in you '
                     'exercising less? Or does exercising result in you being less stressed? Or is it both? Testing the bi-directional '
                     'stress-exercise association at the group and person (N of 1) level. Annals of Behavioral Medicine 51(6):799-809. '
                     'Data: OSF https://osf.io/kmszn (node ym9sr). NHLBI R01 HL115941.'),
        'license': 'none stated', 'redistribute': False, 'access': 'open download', 'people': 79,
        'design': 'observational EMA cohort (12 months) with a randomized feedback arm from month 6',
        'has': {'intention': True, 'behavior': True, 'report': True, 'prompt': False, 'measure': True, 'turn': False},
        'notes': (
            'Intermittently exercising, otherwise healthy adults recruited around Columbia University, 2014-2015, followed ~1 year '
            '(median 363 days). t = days since the baseline visit (date_bl). '
            'Intention: the morning EMA item "How likely are you to exercise today for 30 minutes or more at moderate or vigorous level?" '
            '(EMA_AM_ExpExercise, 0-10) is the strength; strictly it is a behavioral expectation (self-prediction), the closest item to '
            'intention strength in the study. Target 1 on physical_activity.exercise_30min, the same day. '
            'Enactment: Exercise_any from the Fitbit = any bout of >=30 min of moderate/vigorous activity that day (identical to the '
            'derived modvig_act). Bouts seem to tolerate interrupted minutes: on bout days the MVPA minutes inside bouts '
            '(Exercise_minutes, emitted as physical_activity.mvpa_bout_minutes) go down to 20, so the bout rule is probably >=20 of 30 '
            'minutes; a stricter >=24-of-30 variant (Exercise_Any_24of30) exists in the file and is not used. Fitbit behavior rows exist '
            'only on valid wear days (fitbit_valid_day: >=6 hours with activity counts >=10); 7,618 non-valid days are left out, '
            'including 746 on which a bout was nevertheless recorded, so non-wear is not read as no exercise. '
            'physical_activity.exercise_30min_self = the evening EMA "Did you exercise today for 30 minutes or more at a moderate or '
            'vigorous level?" (0/1); it agrees only moderately with the Fitbit. '
            'Reports: 5 prompts a day (morning on rising, 3 random text-message links that expired ~70 min after sending, evening); '
            'Completed_* = -1 marks a prompt not sent (703 days without EMA) and those are left out; send times are not in the data, '
            'so latency is unknown. Participants had to keep 65% compliance to stay enrolled. '
            'Measures: momentary stress (midday "just before the prompt, how stressed did you feel?" 0-10), the day\'s stress '
            '(evening), anticipated stress (morning for today, evening for tomorrow), and the study\'s own scale scores from the '
            'questionnaire file at baseline and monthly (PSS-14, STAI state, ENRICHD social support, Paffenbarger kcal/week, '
            'Holmes-Rahe life change units) and baseline only (Rosenberg self-esteem, Pearlin mastery, LOT optimism, anxiety '
            'sensitivity). Stressor checklists, sedentary-bout and weather variables are not converted. '
            'Design events not in rows: at month 6 people were randomized (group 1 = 37 people, documented to receive their '
            'personalized "stress fingerprint" model; group 2 = 39 without; -1 = 3 people not randomized). A later, undocumented '
            'incentive phase ran (Motiv_Consent, Winner, Prize_Eligible); its weeks are flagged incentive_week on intention rows. '
            'The OSF project also has a "Data Request Form" node, but the files download without one.')}
TAXONOMY = {
    'behaviors': {'physical_activity.exercise_30min': 'a day with at least one 30-minute bout of moderate-to-vigorous activity, 1/0 (sensor)',
                  'physical_activity.exercise_30min_self': 'self-report of exercising 30+ minutes at moderate-to-vigorous level that day, 1/0',
                  'physical_activity.mvpa_bout_minutes': 'minutes of moderate-to-vigorous activity inside 30-minute exercise bouts that day (sensor)'},
    'constructs': {'perceived_stress': 'how stressful life feels: PSS over the last month, or an EMA rating of the moment or the day (instrument says which)',
                   'anticipated_stress': 'how stressful the person expects the coming day to be',
                   'self_esteem': 'global self-worth (Rosenberg)', 'mastery': 'sense of control over one\'s life (Pearlin Mastery)',
                   'optimism': 'dispositional optimism (Life Orientation Test)', 'anxiety_sensitivity': 'fear of anxiety-related sensations (ASI)',
                   'social_support': 'perceived social support (ENRICHD ESSI)',
                   'life_events': 'stressful life events in the recent past, weighted (Holmes-Rahe life change units)'},
    'crosswalk': {}}

NODE = 'https://api.osf.io/v2/nodes/ym9sr/files/osfstorage/'
FILES = {'stressr01_daily_data_20160914.csv': 'daily.csv', 'stressr01_questionnaire_data.csv': 'questionnaire.csv',
         'Codebook Stress R01.docx': 'codebook.docx'}
MAX = 200 * 2 ** 20

def fetch(raw):
    if all(os.path.exists(os.path.join(raw, f)) for f in FILES.values()): return
    req = urllib.request.Request(NODE, headers={'User-Agent': 'behavior-benchmarks'})
    listing = json.load(urllib.request.urlopen(req))['data']
    for item in listing:
        a = item['attributes']; out = FILES.get(a['name'])
        if not out or os.path.exists(os.path.join(raw, out)): continue
        if a['size'] and a['size'] > MAX: raise SystemExit(f'{a["name"]} is over 200 MB')
        p = os.path.join(raw, out)
        urllib.request.urlretrieve(item['links']['download'], p + '.part'); os.replace(p + '.part', p)
    miss = [f for f in FILES.values() if not os.path.exists(os.path.join(raw, f))]
    if miss: raise SystemExit(f'{DS}: not found on OSF: {miss}')

def num(s):
    try: return float(s)
    except (TypeError, ValueError): return None

def day(s):
    s = (s or '').strip()
    if not s: return None
    m, d, y = s.split('/'); y = int(y); y += 2000 if y < 100 else 0
    return date(y, int(m), int(d))

PROMPTS = (('Completed_AM', 'the morning (on rising)'), ('Completed_midday_1', 'about 70 minutes (random text prompt)'),
           ('Completed_midday_2', 'about 70 minutes (random text prompt)'), ('Completed_midday_3', 'about 70 minutes (random text prompt)'),
           ('Completed_PM', 'the evening'))
# Study-scored scales in the questionnaire file: column stem -> (construct, instrument, range); suffix _BL or _01.._12.
SCALES = {'PSS_Sum': ('perceived_stress', 'Perceived Stress Scale, 14 items, sum (last month)', [0, 56]),
          'STAI_Score': ('anxiety', 'STAI state anxiety, 20 items, sum', [20, 80]),
          'essi_score': ('social_support', 'ENRICHD Social Support Instrument, 7 items, sum', [8, 34]),
          'paff_sum': ('activity_level', 'Paffenbarger Physical Activity Questionnaire, kcal per week', None),
          'LSI_Score': ('life_events', 'Holmes-Rahe life stress inventory, life change units', None),
          'RSE_Sum': ('self_esteem', 'Rosenberg Self-Esteem Scale, 10 items, sum', [10, 40]),
          'PMI_Score': ('mastery', 'Pearlin Mastery Scale, 7 items, sum', [7, 28]),
          'LOT_Sum': ('optimism', 'Life Orientation Test (12 items, 4 fillers), sum', [0, 32]),
          'ASI_Sum': ('anxiety_sensitivity', 'Anxiety Sensitivity Index, 16 items, sum', [0, 64])}

def build(raw):
    rows, data = [], list(csv.DictReader(open(os.path.join(raw, 'daily.csv'), newline='')))
    t0 = {}
    for r in data:
        d = day(r['date_bl']) or day(r['act_date'])
        t0[r['id']] = min(t0.get(r['id'], d), d, day(r['act_date']))
    data.sort(key=lambda r: (r['id'], day(r['act_date'])))
    asked = {}
    for r in data:
        u = r['id']; t = (day(r['act_date']) - t0[u]).days
        E = lambda seq, kind, **k: rows.append(ev(DS, DOMAIN, u, t, seq, kind, **k))
        for i, (col, within) in enumerate(PROMPTS):
            c = num(r[col])
            if c is None or c < 0: continue           # -1 = prompt not sent that day
            n = asked.get(u, 0); asked[u] = n + 1
            E(i, 'report', asked_by='app', answered=c == 1, latency=None, value=None, within=within, asked_index=n, prompt=col.replace('Completed_', ''))
        x = num(r['EMA_AM_ExpExercise'])
        if x is not None:
            E(0, 'intention', behavior='physical_activity.exercise_30min', target=1, unit_of_measure='day with a 30-min MVPA bout (1/0)',
              horizon='day', cue=None, set_by='self', strength=x, strength_range=[0, 10], incentive_week=num(r['InMotivWeek']) == 1)
        x = num(r['EMA_AM_ExpStress'])
        if x is not None: E(0, 'measure', construct='anticipated_stress', instrument='morning EMA: how stressful do you expect today to be? 0-10', value=x, range=[0, 10])
        for k in (1, 2, 3):
            x = num(r[f'EMA_Day_Stress_{k}'])
            if x is not None:
                E(k, 'measure', construct='perceived_stress', instrument='random EMA: just before the prompt, how stressed did you feel? 0-10',
                  value=x, range=[0, 10], when=(r[f'EMA_Day_Time_{k}'] or None))
        x = num(r['EMA_PM_ActStress'])
        if x is not None: E(4, 'measure', construct='perceived_stress', instrument='evening EMA: overall how stressful was your day? 0-10', value=x, range=[0, 10])
        x = num(r['EMA_PM_ExpStress'])
        if x is not None: E(4, 'measure', construct='anticipated_stress', instrument='evening EMA: how stressful do you think tomorrow will be? 0-10 (rated the evening before)', value=x, range=[0, 10])
        x = num(r['EMA_PM_ActExercise'])
        if x is not None:
            E(5, 'behavior', behavior='physical_activity.exercise_30min_self', value=int(x), unit_of_measure='day with 30+ min MVPA (1/0)', source='self', window='day')
        if num(r['fitbit_valid_day']) == 1 and num(r['Exercise_any']) is not None:
            E(5, 'behavior', behavior='physical_activity.exercise_30min', value=int(num(r['Exercise_any'])), unit_of_measure='day with a 30-min MVPA bout (1/0)',
              source='sensor', window='day', bouts=int(num(r['Exercise_bouts']) or 0))
            E(5, 'behavior', behavior='physical_activity.mvpa_bout_minutes', value=num(r['Exercise_minutes']), unit_of_measure='minutes', source='sensor', window='day')
    for q in csv.DictReader(open(os.path.join(raw, 'questionnaire.csv'), newline='')):
        u = q['id']
        if u not in t0: continue                       # one questionnaire-only person never reached the daily phase
        for wave in ['BL'] + [f'{m:02d}' for m in range(1, 13)]:
            when = day(q.get('date_bl')) if wave == 'BL' else day(q.get(f'date_m{wave}'))
            if when is None: continue
            t = (when - t0[u]).days
            for stem, (con, inst, rng) in SCALES.items():
                v = num(q.get(f'{stem}_{wave}'))
                if v is None or v < 0: continue        # negative = missing code
                rows.append(ev(DS, DOMAIN, u, t, 6, 'measure', construct=con, instrument=inst, value=v, range=rng,
                               when='baseline' if wave == 'BL' else f'month {int(wave)}'))
    return rows
